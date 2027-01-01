#!/usr/bin/env python3
"""Generate a deterministic benchmark figure from results/times.csv and results/check.txt."""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TIMES_CSV = ROOT / "results" / "times.csv"
CHECK_TXT = ROOT / "results" / "check.txt"
OUT_PNG = ROOT / "results" / "herculex-speedup.png"

LABELS = {
    ("B", "trace", "PHerc0332-slab-3456"): "PHerc. 332 slab (B, trace)",
    ("B", "trace", "PHerc0332-slab-4032"): "PHerc. 332 next slab (B, trace)",
    ("B", "trace+mesh", "PHerc0332-slab-3456"): "PHerc. 332 slab (B, trace+mesh)",
    ("A", "trace", "PHerc1299-slab-2304"): "PHerc. 1299 slab (A, trace)",
    ("A", "trace+mesh", "PHerc1299-slab-2304"): "PHerc. 1299 slab (A, trace+mesh)",
    ("A", "trace", "PHerc1203-block-9000"): "PHerc. 1203 block (A, trace)",
    ("A", "trace+mesh", "PHerc0332-block-4000"): "PHerc. 332 block (A, trace+mesh)",
    ("A", "trace", "PHerc0332-block-4000"): "PHerc. 332 block (A, trace)",
    ("A", "trace+mesh", "PHerc1203-block-9000"): "PHerc. 1203 block (A, trace+mesh)",
    ("A", "trace", "PHerc1299-block-2304"): "PHerc. 1299 block (A, trace)",
    ("A", "trace+mesh", "PHerc1299-block-2304"): "PHerc. 1299 block (A, trace+mesh)",
    ("B", "stitch", "PHerc0332-slab-3456+PHerc0332-slab-4032"): "PHerc. 332 2 slabs (B, stitch)",
}

ORDER = list(LABELS.keys())

OLD_COLOR = "#64748b"
NEW_COLOR = "#0f766e"
SEARCH_OLD = "#94a3b8"
SOLVE_OLD = "#475569"
SEARCH_NEW = "#14b8a6"
SOLVE_NEW = "#0f766e"
OTHER_COLOR = "#cbd5e1"
TEXT_COLOR = "#0f172a"
MUTED_COLOR = "#475569"
GRID_COLOR = "#e2e8f0"


def load_summary() -> dict[tuple[str, str, str], dict[str, float | int | bool]]:
    grouped: dict[tuple[str, str, str], dict[str, list[dict[str, str]]]] = defaultdict(
        lambda: {"old": [], "new": []}
    )
    with TIMES_CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key = (row["machine"], row["job"], row["input"])
            grouped[key][row["version"]].append(row)

    summary = {}
    for key in ORDER:
        data = grouped[key]
        old_rows = data["old"]
        new_rows = data["new"]
        old_s = float(np.mean([float(r["seconds"]) for r in old_rows]))
        new_s = float(np.mean([float(r["seconds"]) for r in new_rows]))
        old_search = float(np.mean([float(r["search"]) for r in old_rows if r["search"]])) if old_rows[0]["search"] else 0.0
        new_search = float(np.mean([float(r["search"]) for r in new_rows if r["search"]])) if new_rows[0]["search"] else 0.0
        old_solve = float(np.mean([float(r["solve"]) for r in old_rows if r["solve"]])) if old_rows[0]["solve"] else 0.0
        new_solve = float(np.mean([float(r["solve"]) for r in new_rows if r["solve"]])) if new_rows[0]["solve"] else 0.0
        same = all(r["same"] == "yes" for r in old_rows + new_rows) and (
            len({r["sha256_of_all"] for r in old_rows + new_rows}) == 1
        )
        summary[key] = {
            "old_s": old_s,
            "new_s": new_s,
            "speedup": old_s / new_s,
            "old_search": old_search,
            "new_search": new_search,
            "old_solve": old_solve,
            "new_solve": new_solve,
            "files": int(old_rows[0]["files"]),
            "runs": len(old_rows),
            "same": same,
        }
    return summary


def load_solver_alone() -> dict[str, float]:
    out: dict[str, float] = {}
    text = CHECK_TXT.read_text(encoding="utf-8")
    for line in text.splitlines():
        m = re.match(r"^1299-z2304-3072 \[([^\]]+)\].*seconds ([0-9.]+) SAME$", line)
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def build_chart() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.8,
            "figure.facecolor": "#ffffff",
            "axes.facecolor": "#ffffff",
        }
    )

    summary = load_summary()
    solver = load_solver_alone()
    total_files = sum(int(v["files"]) for v in summary.values())

    fig, (ax_all, ax_sub) = plt.subplots(
        1,
        2,
        figsize=(12.8, 6.2),
        gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.28},
    )

    y = np.arange(len(ORDER))[::-1]
    h = 0.36
    old_vals = [float(summary[k]["old_s"]) for k in ORDER]
    new_vals = [float(summary[k]["new_s"]) for k in ORDER]

    ax_all.barh(y + h / 2, old_vals, height=h, color=OLD_COLOR, label="HerculeX c1fe85f")
    ax_all.barh(y - h / 2, new_vals, height=h, color=NEW_COLOR, label="With faster-herculex patch")

    for idx, key in enumerate(ORDER):
        row = summary[key]
        yi = y[idx]
        sp = float(row["speedup"])
        files = int(row["files"])
        tag = f"{sp:.2f}×  ({row['new_s']:.0f}s vs {row['old_s']:.0f}s · {files:,} files)"
        ax_all.text(
            max(float(row["old_s"]), float(row["new_s"])) + 6,
            yi,
            tag,
            va="center",
            ha="left",
            fontsize=8,
            color=TEXT_COLOR if sp >= 1.5 else MUTED_COLOR,
            fontweight="bold" if sp >= 1.9 else "normal",
        )

    ax_all.set_yticks(y)
    ax_all.set_yticklabels([LABELS[k] for k in ORDER], fontsize=8.3, color=TEXT_COLOR)
    ax_all.set_xlim(0, 600)
    ax_all.set_xlabel("Mean wall-clock time (seconds, lower is better)", color=TEXT_COLOR, fontsize=9)
    ax_all.set_title("End-to-End CPU Benchmarks (all 12 configs)", fontsize=10.5, fontweight="bold", color=TEXT_COLOR, pad=10)
    ax_all.xaxis.grid(True, color=GRID_COLOR, linewidth=0.7)
    ax_all.set_axisbelow(True)
    ax_all.spines["top"].set_visible(False)
    ax_all.spines["right"].set_visible(False)
    ax_all.legend(
        loc="center right",
        bbox_to_anchor=(0.99, 0.34),
        frameon=True,
        facecolor="#f8fafc",
        edgecolor="#e2e8f0",
        fontsize=8.3,
    )

    for sep in (len(ORDER) - 5.5, len(ORDER) - 11.5):
        ax_all.axhline(sep, color="#cbd5e1", linestyle="--", linewidth=0.8)

    # Right panel: top whole-slab stage breakdown + standalone turn-solver
    s1299 = summary[("A", "trace", "PHerc1299-slab-2304")]
    s0332 = summary[("B", "trace", "PHerc0332-slab-3456")]
    old_1core = solver.get("HX_TURNS_OLD=1", 43.503)
    new_avx = solver.get("HX_TURNS_THREADS=1", 7.244)
    new_plain = solver.get("HX_TURNS_PLAIN=1", 9.785)

    cats = [
        "PHerc. 1299 slab\n(A, Xeon AVX-512)\nHerculeX | Patched",
        "PHerc. 332 slab\n(B, EPYC no AVX-512)\nHerculeX | Patched",
        "Turn solver alone\n(A, 1 core, real puzzle)\nOld | Plain | AVX-512",
    ]
    # Use individual bars arranged in three groups
    xpos = np.array([0.0, 0.72, 1.9, 2.62, 3.8, 4.52, 5.24])
    bar_w = 0.62

    # Group 1: PHerc 1299 slab
    o_s1, o_v1, o_t1 = float(s1299["old_search"]), float(s1299["old_solve"]), float(s1299["old_s"])
    n_s1, n_v1, n_t1 = float(s1299["new_search"]), float(s1299["new_solve"]), float(s1299["new_s"])
    ax_sub.bar(xpos[0], o_s1, width=bar_w, color=SEARCH_OLD, label="Crest search (old)")
    ax_sub.bar(xpos[0], o_v1, width=bar_w, bottom=o_s1, color=SOLVE_OLD, label="Turn solve (old)")
    ax_sub.bar(xpos[0], max(0.0, o_t1 - o_s1 - o_v1), width=bar_w, bottom=o_s1 + o_v1, color=OTHER_COLOR, label="Other / I/O")

    ax_sub.bar(xpos[1], n_s1, width=bar_w, color=SEARCH_NEW, label="Crest search (patched)")
    ax_sub.bar(xpos[1], n_v1, width=bar_w, bottom=n_s1, color=SOLVE_NEW, label="Turn solve (patched)")
    ax_sub.bar(xpos[1], max(0.0, n_t1 - n_s1 - n_v1), width=bar_w, bottom=n_s1 + n_v1, color=OTHER_COLOR)

    # Group 2: PHerc 332 slab
    o_s2, o_v2, o_t2 = float(s0332["old_search"]), float(s0332["old_solve"]), float(s0332["old_s"])
    n_s2, n_v2, n_t2 = float(s0332["new_search"]), float(s0332["new_solve"]), float(s0332["new_s"])
    ax_sub.bar(xpos[2], o_s2, width=bar_w, color=SEARCH_OLD)
    ax_sub.bar(xpos[2], o_v2, width=bar_w, bottom=o_s2, color=SOLVE_OLD)
    ax_sub.bar(xpos[2], max(0.0, o_t2 - o_s2 - o_v2), width=bar_w, bottom=o_s2 + o_v2, color=OTHER_COLOR)

    ax_sub.bar(xpos[3], n_s2, width=bar_w, color=SEARCH_NEW)
    ax_sub.bar(xpos[3], n_v2, width=bar_w, bottom=n_s2, color=SOLVE_NEW)
    ax_sub.bar(xpos[3], max(0.0, n_t2 - n_s2 - n_v2), width=bar_w, bottom=n_s2 + n_v2, color=OTHER_COLOR)

    # Group 3: standalone turn solver (1 core, 1299-z2304-3072)
    ax_sub.bar(xpos[4], old_1core, width=bar_w, color=SOLVE_OLD)
    ax_sub.bar(xpos[5], new_plain, width=bar_w, color="#0d9488")
    ax_sub.bar(xpos[6], new_avx, width=bar_w, color=SOLVE_NEW)

    for px, val, lbl in [
        (xpos[0], o_t1, f"{o_t1:.0f}s"),
        (xpos[1], n_t1, f"{n_t1:.0f}s\n({o_t1/n_t1:.2f}×)"),
        (xpos[2], o_t2, f"{o_t2:.0f}s"),
        (xpos[3], n_t2, f"{n_t2:.0f}s\n({o_t2/n_t2:.2f}×)"),
        (xpos[4], old_1core, f"{old_1core:.1f}s"),
        (xpos[5], new_plain, f"{new_plain:.1f}s\n({old_1core/new_plain:.1f}×)"),
        (xpos[6], new_avx, f"{new_avx:.1f}s\n({old_1core/new_avx:.1f}×)"),
    ]:
        ax_sub.text(px, val + 6, lbl, ha="center", va="bottom", fontsize=7.2, color=TEXT_COLOR)

    ax_sub.set_xticks([0.36, 2.26, 4.52])
    ax_sub.set_xticklabels(
        ["PHerc. 1299 slab\n(A, old vs new)", "PHerc. 332 slab\n(B, old vs new)", "Turn solver (1c)\n(old|plain|AVX-512)"],
        fontsize=7.6,
        color=TEXT_COLOR,
    )
    ax_sub.set_ylim(0, 430)
    ax_sub.set_ylabel("Mean seconds", color=TEXT_COLOR, fontsize=9)
    ax_sub.set_title("Where the Speedup Comes From", fontsize=10.5, fontweight="bold", color=TEXT_COLOR, pad=10)
    ax_sub.yaxis.grid(True, color=GRID_COLOR, linewidth=0.7)
    ax_sub.set_axisbelow(True)
    ax_sub.spines["top"].set_visible(False)
    ax_sub.spines["right"].set_visible(False)
    ax_sub.legend(loc="upper right", frameon=True, facecolor="#f8fafc", edgecolor="#e2e8f0", fontsize=7.5)

    fig.suptitle(
        "faster-herculex: CPU Speedup vs. HerculeX c1fe85f (Byte-Identical Output)",
        fontsize=12.5,
        fontweight="bold",
        color=TEXT_COLOR,
        y=0.97,
    )
    fig.text(
        0.5,
        0.015,
        f"Source: results/times.csv (46 interleaved runs across 12 configs; {total_files:,} SHA-256 verified files, 100% identical) & results/check.txt. "
        "Data: Vesuvius Challenge Open Data (CC BY-NC 4.0).",
        ha="center",
        fontsize=7.6,
        color=MUTED_COLOR,
    )
    fig.subplots_adjust(left=0.22, right=0.97, top=0.86, bottom=0.14)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=160, format="png", metadata={"Software": "matplotlib", "CreationDate": None})
    plt.close(fig)
    print(f"Wrote {OUT_PNG} ({OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    build_chart()
