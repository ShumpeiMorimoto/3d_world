from pathlib import Path

import bpy
import mathutils

FONT_PATH = (
    Path(__file__).resolve().parents[3]
    / ".cache"
    / "assets"
    / "fonts"
    / "noto-sans-jp"
    / "NotoSansJP-VF.ttf"
)


def load_font() -> bpy.types.VectorFont | None:
    if FONT_PATH.exists():
        return bpy.data.fonts.load(str(FONT_PATH), check_existing=True)
    return None


def text_mesh(
    text: str,
    max_w: float,
    max_h: float,
    depth: float,
    stacked: bool = False,
    font: bpy.types.VectorFont | None = None,
    bold: float = 0.0,
    resolution: int = 12,
) -> bpy.types.Mesh:
    curve = bpy.data.curves.new("neon_text", "FONT")
    curve.body = "\n".join(text) if stacked else text
    curve.size = 1.0
    curve.extrude = depth / 2
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.space_line = 0.95
    curve.offset = bold
    curve.resolution_u = resolution
    if font is not None:
        curve.font = font
    obj = bpy.data.objects.new("neon_text", curve)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj)
    bpy.data.curves.remove(curve)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    k = min(max_w / w, max_h / h)
    shift = mathutils.Matrix.Translation(
        (-(max(xs) + min(xs)) / 2 * k, -(max(ys) + min(ys)) / 2 * k, 0.0)
    )
    mesh.transform(shift @ mathutils.Matrix.Diagonal((k, k, 1.0, 1.0)))
    return mesh
