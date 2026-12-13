from collections.abc import Callable
from pathlib import Path

import bpy
import numpy as np

REPO = Path(__file__).resolve().parents[3]
ROOT = REPO / ".cache" / "derived" / "facade_study"
AMBIENT = REPO / ".cache" / "assets" / "ambientcg"


def load_map(pack: str, kind: str, size: int) -> np.ndarray:
    path = AMBIENT / pack / f"{pack}_1K-PNG_{kind}.png"
    img = bpy.data.images.load(str(path), check_existing=True)
    img.scale(size, size)
    px = np.array(img.pixels[:], dtype=np.float32)
    bpy.data.images.remove(img)
    return px.reshape(size, size, 4)


def save_png(path: Path, rgba: np.ndarray, colorspace: str = "sRGB") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w = rgba.shape[:2]
    img = bpy.data.images.new(path.stem, w, h, alpha=True)
    img.colorspace_settings.name = colorspace
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.clip(rgba, 0.0, 1.0).astype(np.float32).ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def cached(name: str, build: Callable[[], np.ndarray], colorspace: str = "sRGB") -> Path:
    path = ROOT / f"{name}.png"
    if not path.exists():
        save_png(path, build(), colorspace)
    return path
