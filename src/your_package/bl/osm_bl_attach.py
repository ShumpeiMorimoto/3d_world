from pathlib import Path

import bpy

from your_package.bl.kit_library import KitLibrary
from your_package.bl.osm_plan_fine import fine_stem, is_fine
from your_package.bl.osm_plan_types import Attach

THEMES = ("shibuya", "fine")


def _library(theme: str) -> KitLibrary:
    return KitLibrary("coded", "", root_glob=theme, file_glob="*.glb")


def place_attachments(
    attachments: tuple[Attach, ...], coll: bpy.types.Collection, colormap: Path
) -> int:
    """Instance the assets of the shibuya and fine themes; returns the triangle count."""
    libs = {
        t: _library(t) for t in THEMES if any(is_fine(a.name) == (t == "fine") for a in attachments)
    }
    tris = 0
    for a in attachments:
        fine = is_fine(a.name)
        lib = libs["fine" if fine else "shibuya"]
        obj = lib.place(
            fine_stem(a.name),
            coll,
            (a.x, a.y, a.z),
            a.rot_deg,
            scale=a.scale,
            tilt_deg=(a.tilt_x_deg, a.tilt_y_deg),
        )
        tris += sum(len(p.vertices) - 2 for p in obj.data.polygons)
    image = bpy.data.images.load(str(colormap))
    for lib in libs.values():
        mat = lib.material("colormap")
        tree = mat.node_tree if mat is not None else None
        if tree is None:
            continue
        for node in tree.nodes:
            if node.type == "TEX_IMAGE":
                node.image = image
                node.interpolation = "Closest"
    return tris
