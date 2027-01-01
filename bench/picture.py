"""picture.py WORK INPUT OUT.png: one slice of a traced block, HerculeX as it is (left) and with the patch (right)."""
import colorsys
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

POINT = np.dtype([(name, "<f4") for name in "x y z nx ny nz score cosw sinw spacing theta".split()]
                 + [(name, "<i4") for name in "cell count piece turn".split()])
COLORS = np.array([[int(255 * v) for v in colorsys.hsv_to_rgb((i * 0.381966) % 1, 0.75, 1)] for i in range(64)], "u1")
SIZE, START = 700, 350


def side(graph, prediction, corner, middle):
    raw = np.fromfile(graph, "u1")
    count = int(raw[:8].view("<i8")[0])
    points = raw[16 : 16 + POINT.itemsize * count].view(POINT)
    kept = raw[16 + POINT.itemsize * count :].view("<i4") >= 0
    z, y, x = points["z"] - corner[0], points["y"] - corner[1], points["x"] - corner[2]
    near = kept & (abs(z - middle) <= 6)
    part = prediction[middle, START : START + SIZE, START : START + SIZE]
    image = np.array(Image.fromarray(np.repeat((part[..., None] > 0) * np.uint8(60), 3, 2)).resize((2 * SIZE, 2 * SIZE), 0))
    row, column = ((y[near] - START) * 2).astype(int), ((x[near] - START) * 2).astype(int)
    color = COLORS[points["turn"][near] % 64]
    for down in range(-2, 4):
        for right in range(-2, 4):
            inside = (row + down >= 0) & (column + right >= 0) & (row + down < 2 * SIZE) & (column + right < 2 * SIZE)
            image[(row + down)[inside], (column + right)[inside]] = color[inside]
    return image


def main():
    work, name, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    test = json.loads((work / "data" / name / "test.json").read_text())
    corner = [int(part.split(":")[0]) for part in test["box"].split(",")]
    prediction = np.load(work / "data" / name / "surface.npy", mmap_mode="r")
    images = [side(work / "out" / f"trace-{name}-{v}" / "surfels.bin", prediction, corner, 256) for v in ("old", "new")]
    print(name, "pictures the same:", bool((images[0] == images[1]).all()))
    sheet = np.full((2 * SIZE + 60, 4 * SIZE + 20, 3), 255, "u1")
    sheet[60:, : 2 * SIZE], sheet[60:, 2 * SIZE + 20 :] = images
    sheet = Image.fromarray(sheet)
    draw, font = ImageDraw.Draw(sheet), ImageFont.load_default(36)
    draw.text((10, 8), f"{test['scroll']}, slice {corner[0] + 256}: HerculeX as it is", "black", font=font)
    draw.text((2 * SIZE + 30, 8), "with the patch", "black", font=font)
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(out)


main()
