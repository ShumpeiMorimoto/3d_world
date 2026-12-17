from pathlib import Path

import bpy
import numpy as np


def retextured_material(
    base: bpy.types.Material, image_path: Path, name: str
) -> bpy.types.Material:
    mat = base.copy()
    mat.name = name
    tree = mat.node_tree
    assert tree is not None
    image = bpy.data.images.load(str(image_path))
    for node in tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image = image
    return mat


def assign(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    for slot in obj.material_slots:
        slot.link = "OBJECT"
        slot.material = mat


def tinted_copy(
    base: bpy.types.Material, factor: tuple[float, float, float], name: str
) -> bpy.types.Material:
    mat = base.copy()
    mat.name = name
    tree = mat.node_tree
    assert tree is not None
    for node in tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            c = node.inputs["Base Color"].default_value
            node.inputs["Base Color"].default_value = (
                c[0] * factor[0],
                c[1] * factor[1],
                c[2] * factor[2],
                c[3],
            )
    return mat


def tint_object(
    obj: bpy.types.Object,
    factor: tuple[float, float, float],
    cache: dict[tuple[str, tuple[float, float, float]], bpy.types.Material],
    only_prefix: str = "",
) -> None:
    for slot in obj.material_slots:
        base = slot.material
        if base is None or not base.name.startswith(only_prefix):
            continue
        key = (base.name, factor)
        if key not in cache:
            cache[key] = tinted_copy(base, factor, f"{base.name}_t{len(cache)}")
        slot.link = "OBJECT"
        slot.material = cache[key]


def tinted_texture_material(
    base: bpy.types.Material, factor: tuple[float, float, float], name: str, source: Path
) -> bpy.types.Material:
    mat = base.copy()
    mat.name = name
    tree = mat.node_tree
    assert tree is not None
    for node in tree.nodes:
        if node.type != "TEX_IMAGE" or node.image is None:
            continue
        src = bpy.data.images.load(str(source))
        w, h = src.size
        px = np.empty(w * h * 4, dtype=np.float32)
        src.pixels.foreach_get(px)
        px = px.reshape(-1, 4)
        px[:, :3] = np.clip(px[:, :3] * np.array(factor, dtype=np.float32), 0.0, 1.0)
        img = bpy.data.images.new(name, w, h)
        img.pixels.foreach_set(px.ravel())
        img.pack()
        node.image = img
    return mat
