from pathlib import Path

import bpy
import numpy as np

from your_package.bl.coded.palette import EXTRA_RGB, PAL, TEX_SIZE

CELL = 16


def write_colormap(src: Path, dst: Path) -> None:
    image = bpy.data.images.load(str(src))
    w, h = image.size
    pixels = np.array(image.pixels[:], dtype=np.float32).reshape(h, w, 4)
    for name, rgb in EXTRA_RGB.items():
        px, py = PAL[name]
        x0, y0 = px * w // TEX_SIZE - CELL // 2, py * h // TEX_SIZE - CELL // 2
        pixels[h - y0 - CELL : h - y0, x0 : x0 + CELL] = (*rgb, 1.0)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(dst)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)
