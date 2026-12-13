from pathlib import Path

import bpy
import numpy as np

from your_package import polyhaven
from your_package.bl.materials import pbr_material

FACADE_ROOT = (
    Path(__file__).resolve().parents[3] / ".cache" / "assets" / "ambientcg" / "facade-night" / "x"
)
FACADE_IDS = (
    "Facade012",
    "Facade013",
    "Facade014",
    "Facade015",
    "Facade016",
    "Facade017",
    "Facade018A",
    "Facade019A",
    "Facade020A",
)
MUTED_SATURATION = 0.2
MUTED_IDS = ("Facade015", "Facade019A")
DENSE = (64.0, 100.0)
SPARSE = (26.0, 34.0)
FACADE_TILE_UV = {fid: (DENSE if i < 5 else SPARSE) for i, fid in enumerate(FACADE_IDS)}


DERIVED = Path(__file__).resolve().parents[3] / ".cache" / "derived" / "neo_city"
TEX_PX = 1024


def _shrunk(path: Path, tag: str) -> Path:
    dst = DERIVED / f"{tag}_{path.stem}.jpg"
    if not dst.exists():
        DERIVED.mkdir(parents=True, exist_ok=True)
        img = bpy.data.images.load(str(path))
        img.scale(TEX_PX, TEX_PX)
        img.filepath_raw = str(dst)
        img.file_format = "JPEG"
        img.save()
        bpy.data.images.remove(img)
    return dst


def _image(path: Path, colorspace: str, tag: str) -> bpy.types.Image:
    img = bpy.data.images.load(str(_shrunk(path, tag)), check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def _tex(tree: bpy.types.NodeTree, img: bpy.types.Image, y: float) -> bpy.types.Node:
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    node.location = (-600, y)
    return node


def _muted(tree: bpy.types.NodeTree, src: bpy.types.NodeSocket, y: float) -> bpy.types.NodeSocket:
    node = tree.nodes.new("ShaderNodeHueSaturation")
    node.inputs["Saturation"].default_value = MUTED_SATURATION
    node.location = (-300, y)
    tree.links.new(src, node.inputs["Color"])
    return node.outputs["Color"]


def facade_material(index: int, emission: float) -> bpy.types.Material:
    fid = FACADE_IDS[index % len(FACADE_IDS)]
    d = FACADE_ROOT / fid
    mat = bpy.data.materials.new(f"facade_{fid}")
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    color = _tex(tree, _image(d / f"{fid}_2K-JPG_Color.jpg", "sRGB", fid), 300)
    rough = _tex(tree, _image(d / f"{fid}_2K-JPG_Roughness.jpg", "Non-Color", fid), 0)
    normal = _tex(tree, _image(d / f"{fid}_2K-JPG_NormalGL.jpg", "Non-Color", fid), -300)
    emit = _tex(tree, _image(d / f"{fid}_2K-JPG_Emission.jpg", "sRGB", fid), -600)
    nmap = tree.nodes.new("ShaderNodeNormalMap")
    color_out, emit_out = color.outputs["Color"], emit.outputs["Color"]
    if fid in MUTED_IDS:
        color_out, emit_out = _muted(tree, color_out, 300), _muted(tree, emit_out, -600)
    tree.links.new(color_out, bsdf.inputs["Base Color"])
    tree.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    tree.links.new(normal.outputs["Color"], nmap.inputs["Color"])
    tree.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    tree.links.new(emit_out, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = emission
    bsdf.inputs["Metallic"].default_value = 0.2
    return mat


def _wet_roughness(src: Path, factor: float) -> bpy.types.Image:
    img = bpy.data.images.load(str(src), check_existing=True)
    img.scale(TEX_PX, TEX_PX)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, :3] = np.clip(px[:, :3] * factor, 0.04, 1.0)
    out = bpy.data.images.new("asphalt_wet_rough", w, h)
    out.pixels.foreach_set(px.reshape(-1))
    dst = DERIVED / f"asphalt_wet_rough_{factor:.2f}.jpg"
    DERIVED.mkdir(parents=True, exist_ok=True)
    out.filepath_raw = str(dst)
    out.file_format = "JPEG"
    out.save()
    bpy.data.images.remove(out)
    final = bpy.data.images.load(str(dst), check_existing=True)
    final.colorspace_settings.name = "Non-Color"
    return final


def wet_asphalt(wet_factor: float) -> bpy.types.Material:
    maps = polyhaven.ensure_texture("asphalt_02", maps=("Diffuse", "nor_gl", "Rough"), res="2k")
    small = {k: _shrunk(v, "asphalt") for k, v in maps.items() if k != "Rough"}
    mat = pbr_material("asphalt_wet", small)
    tree = mat.node_tree
    assert tree is not None
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    rough = _tex(tree, _wet_roughness(maps["Rough"], wet_factor), 0)
    tree.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def sidewalk() -> bpy.types.Material:
    maps = polyhaven.ensure_texture(
        "concrete_pavement", maps=("Diffuse", "nor_gl", "Rough"), res="2k"
    )
    return pbr_material("sidewalk", {k: _shrunk(v, "sidewalk") for k, v in maps.items()})
