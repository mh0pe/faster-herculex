"""run.py WORK INPUT [INPUT...] [--rounds N] [--mesh] [--threads N]: trace with HerculeX as it is and with the patch, in turns.

Every file that the tracer writes is hashed and compared, not only surfels.bin. The one value left out is "seconds" in
record.json, the run's own clock. Without --mesh the tracer writes the traced points only (--skip-emit), which is how
HerculeX runs it for a slab; with --mesh it also writes every sheet as a tifxyz surface.
run.py WORK --stitch INPUT INPUT joins two neighbouring slabs that were traced before, on processors.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


def digest(folder):
    files = {}
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != "log"):
        if path.name == "record.json":
            record = json.loads(path.read_text())
            for key in [k for k in record if "seconds" in k]:
                record.pop(key)
            files[str(path.relative_to(folder))] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
            continue
        sha = hashlib.sha256()
        with open(path, "rb") as data:
            while part := data.read(1 << 24):
                sha.update(part)
        files[str(path.relative_to(folder))] = sha.hexdigest()
    return files


def run(command, out, env):
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    with open(out / "log", "w") as log:
        start = time.monotonic()
        child = subprocess.Popen([str(c) for c in command], stdout=log, stderr=subprocess.STDOUT, env={**os.environ, **env})
        _, status, used = os.wait4(child.pid, 0)
        seconds = time.monotonic() - start
    child.returncode = os.waitstatus_to_exitcode(status)
    if child.returncode:
        sys.exit(f"failed with {child.returncode}: {out / 'log'}")
    return seconds, used.ru_maxrss / 1024**2, used.ru_utime + used.ru_stime


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work", type=Path)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--mesh", action="store_true")
    ap.add_argument("--stitch", action="store_true")
    ap.add_argument("--threads", type=int, default=os.cpu_count())
    ap.add_argument("--csv", type=Path)
    args = ap.parse_args()
    env = {"OMP_NUM_THREADS": str(args.threads), "OMP_WAIT_POLICY": "PASSIVE", "STITCH_GPU": "0", "STITCH_FLATTEN": "cpu"}
    csv = args.csv or args.work / "times.csv"
    if not csv.exists():
        csv.write_text("job,input,round,place,version,seconds,peak_gb,cpu_seconds,search,solve,files,same,sha256_of_all\n")
    jobs = ["+".join(args.inputs)] if args.stitch else args.inputs
    job = "stitch" if args.stitch else "trace+mesh" if args.mesh else "trace"
    bad, first = 0, {}
    for n in range(1, args.rounds + 1):
        for name in jobs:
            for place, side in enumerate(("old", "new") if n % 2 else ("new", "old"), 1):
                out = args.work / "out" / f"{job}-{name}-{side}"
                parts = [args.work / "data" / i for i in name.split("+")]
                tests = [json.loads((p / "test.json").read_text()) for p in parts]
                t, tool = tests[0], args.work / side / "runtime" / "bin"
                common = ["--axis", parts[0] / "axis.json", "--curl", t["curl"], "--stride", 8, "--voxel", t["voxel"],
                          "--sample", t["scroll"], "--scan", t["scan"], "--out", out]
                if args.stitch:
                    units = []
                    for p, u in zip(parts, tests):
                        units += ["--unit", f"{args.work / 'out' / f'trace-{p.name}-{side}'}:{u['box'].split(',')[0]}"]
                    command = [tool / "unroll-stitch", *units, *common, "--mask", parts[0] / "outline.u8", "--mask-dims",
                               ",".join(map(str, t["outline"])), "--min-nodes", 400, "--neighbours", 4, "--neighbours-trust"]
                else:
                    command = [tool / "unroll-trace", "--surface", parts[0] / "surface.npy", "--box", t["box"], *common,
                               "--min-nodes", 200, "--timings", "--save-graph", out, *([] if args.mesh else ["--skip-emit"])]
                seconds, peak, cpu = run(command, out, env)
                files = digest(out)
                want = first.setdefault(name, files)
                same = files == want
                if not same:
                    bad += 1
                    print("DIFFERENT:", [k for k in sorted(set(files) | set(want)) if files.get(k) != want.get(k)][:10])
                log = (out / "log").read_text()
                stage = {k: (re.findall(rf"timing: {k} ([0-9.]+)", log) or [""])[-1] for k in ("crest", "exact_solve")}
                all_of_them = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
                row = [job, name, n, place, side, f"{seconds:.2f}", f"{peak:.2f}", f"{cpu:.1f}", stage["crest"], stage["exact_solve"],
                       len(files), "yes" if same else "NO", all_of_them[:20]]
                with open(csv, "a") as table:
                    table.write(",".join(map(str, row)) + "\n")
                print(*row, flush=True)
    print("ALL SAME" if not bad else "SOMETHING DIFFERS")
    sys.exit(bad > 0)


main()
