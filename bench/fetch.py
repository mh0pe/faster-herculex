"""fetch.py WORK block|slab SCROLL [Z0]: get public data for a test, with HerculeX's own download code.

block  a block of 512 x 1400 x 1400 voxels of the public sheet prediction
slab   a whole slab of 768 slices, cut to the outline of the papyrus as HerculeX does it (5 to 15 GB on disk)
"""
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = "https://vesuvius-challenge-open-data.s3.amazonaws.com/"
MODEL = "surface-20260413222639-surface-m7"
# scan, voxel size in micrometres, turning direction, level of the prediction, CT level for the outline and its step,
# CT folder, centre line and its scale, first slice of the block and of the slab
SCROLLS = {
    "PHerc0332": ("20251211183505", 9.6, -1, 2, 5, 2, "20251211183505-2.399um-0.2m-78keV-masked.zarr",
                  "20251211183505-umbilicus-20260828110920.json", 4, 4000, 3456),
    "PHerc1203": ("20250820131727", 9.362, 1, 0, 4, 1, "20250820131727-9.362um-1.2m-113keV-masked.zarr",
                  "20250820131727-umbilicus-20260924035533.json", 1, 9000, 8640),
    "PHerc1299": ("20260309130042", 9.6, -1, 2, 5, 2, "20260309130042-2.399um-0.2m-78keV-masked.zarr",
                  None, 4, 2304, 2304),
}


def centre_line(scroll, name, scale):
    if name is None:
        return json.loads((HERE / "inputs" / f"{scroll}-axis.json").read_text())
    with urllib.request.urlopen(f"{DATA}{scroll}/representations/umbilicus/{name}", timeout=60) as answer:
        points = json.load(answer)["control_points"]
    return sorted([round(p["z"] / scale, 1), round(p["x"] / scale, 1), round(p["y"] / scale, 1)] for p in points)


def main():
    work, kind, scroll = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    sys.path.insert(0, str(work / "old" / "unroll"))
    from fetch import fetch_box
    from plan import ct_scroll_mask

    scan, voxel, curl, level, ct_level, ct_step, ct, line, scale, block_z, slab_z = SCROLLS[scroll]
    z0 = int(sys.argv[4]) if len(sys.argv) > 4 else block_z if kind == "block" else slab_z
    m7 = f"{DATA}{scroll}/representations/predictions/surfaces/{scan}-{MODEL}-L{level}-th0.2.zarr/0"
    with urllib.request.urlopen(m7 + "/.zarray", timeout=60) as answer:
        shape = json.load(answer)["shape"]
    out = work / "data" / f"{scroll}-{kind}-{z0}"
    out.mkdir(parents=True, exist_ok=True)
    axis = centre_line(scroll, line, scale)
    (out / "axis.json").write_text(json.dumps(axis))
    if kind == "block":
        if scroll == "PHerc1299":
            y0, x0 = 2900, 2900
        else:
            y0, x0 = (max(0, int(np.interp(z0 + 256, [a[0] for a in axis], [a[i] for a in axis])) - 500) for i in (2, 1))
        box, mask = ((z0, z0 + 512), (y0, y0 + 1400), (x0, x0 + 1400)), None
    else:
        kept = work / "data" / f"{scroll}-outline.npy"
        if not kept.exists():
            url = f"{DATA}{scroll}/volumes/{ct}/{ct_level}"
            with urllib.request.urlopen(url + "/.zarray", timeout=60) as answer:
                size = json.load(answer)["shape"]
            fetch_box(url, tuple((0, n) for n in size), str(work / "data" / f"{scroll}-ct.npy"))
            np.save(kept, ct_scroll_mask(np.load(work / "data" / f"{scroll}-ct.npy")[::ct_step, ::ct_step, ::ct_step]))
        mask, z1 = np.load(kept), z0 + 768
        part = mask[z0 // 16 : (z1 + 15) // 16]
        spans = []
        for keep, full in (((0, 2), shape[1]), ((0, 1), shape[2])):
            found = np.flatnonzero(part.any(keep))
            spans.append((max(0, int(found[0]) * 16 - 32), min(full, int(found[-1]) * 16 + 48)))
        box = ((z0, z1), *spans)
        mask.astype("u1").tofile(out / "outline.u8")
    fetch_box(m7, box, str(out / "surface.npy"), mask=mask)
    (out / "test.json").write_text(json.dumps({
        "scroll": scroll, "scan": scan, "voxel": voxel, "curl": curl, "box": ",".join(f"{a}:{b}" for a, b in box),
        "outline": list(mask.shape) if mask is not None else None}, indent=1))
    print(out.name, box)


main()
