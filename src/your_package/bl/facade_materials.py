from dataclasses import dataclass

import bpy

from your_package import polyhaven
from your_package.bl.facade_style import Style, Tex, Tint
from your_package.bl.materials import pbr_material
from your_package.bl.panel_light import CEILING, SHOP
from your_package.bl.sidewalk_texture import sidewalk_maps
from your_package.bl.simple_materials import emissive_material, plain_material

WALK_TILE = 1.2
ASPHALT_TEX = ("asphalt_02", 3.0)
CURB_TEX = ("concrete_floor_01", 2.0)
FRAME_TEX = ("metal_plate_02", 2.0)
ASPHALT_TINT = (0.75, 0.75, 0.78)
PLINTH_TINT = (0.55, 0.55, 0.55)
ROOM_COLORS = ((0.07, 0.065, 0.06), (0.055, 0.06, 0.07), (0.065, 0.055, 0.045))
BLIND_COLORS = ((0.72, 0.68, 0.58), (0.62, 0.6, 0.55), (0.6, 0.36, 0.3))
DARK_BLIND = (0.16, 0.14, 0.12)
SHOP_WALL = (0.62, 0.55, 0.45)
GOODS_COLORS = ((0.7, 0.14, 0.1), (0.12, 0.38, 0.6), (0.82, 0.68, 0.18))
GLASS_THIN_ALPHA = 0.42
INFILL_GAIN = (1.0, 0.94, 0.97, 1.03, 1.06)
GLASS_TINT = (0.10, 0.11, 0.125)
GLASS_UPPER_ALPHA = 0.86
GLASS_SHOP_ALPHA = 0.2

(
    F_WALL,
    F_ACCENT,
    F_FRAME,
    F_GLASS,
    F_ROOM0,
    F_ROOM1,
    F_ROOM2,
    F_BLIND0,
    F_BLIND1,
    F_CURTAIN,
    F_LIGHT,
    F_WOOD,
    F_COUNTER,
    F_INFILL,
    F_GLASS_SHOP,
    F_PLINTH,
    F_INFILL1,
    F_INFILL2,
    F_INFILL3,
    F_INFILL4,
    F_GLASS_THIN,
    F_BLIND_DARK,
    F_SHOP_WALL,
    F_LIGHT_SHOP,
    F_GOODS0,
    F_GOODS1,
    F_GOODS2,
) = range(27)
INFILL_SLOTS = (F_INFILL, F_INFILL1, F_INFILL2, F_INFILL3, F_INFILL4)
G_ASPHALT, G_WALK, G_CURB = range(3)


@dataclass
class FacadeMaterials:
    facade: list[bpy.types.Material]
    facade_tile: dict[int, float]


@dataclass
class GroundMaterials:
    ground: list[bpy.types.Material]
    ground_tile: dict[int, float]


def _pbr(name: str, spec: Tex, metal: bool = False, tint: Tint | None = None):
    maps = ("Diffuse", "nor_gl", "Rough") + (("Metal",) if metal else ())
    return pbr_material(name, polyhaven.ensure_texture(spec[0], maps, "2k"), tint=tint)


def _scaled(tint: Tint | None, gain: float) -> Tint:
    base = tint or (1.0, 1.0, 1.0)
    return (base[0] * gain, base[1] * gain, base[2] * gain)


def _glass(name: str, alpha: float, metallic: float = 1.0) -> bpy.types.Material:
    mat = plain_material(name, GLASS_TINT, roughness=0.04, metallic=metallic)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["IOR"].default_value = 1.5
    mat.surface_render_method = "BLENDED"
    return mat


def build_facade_materials(style: Style) -> FacadeMaterials:
    n = style.name
    rooms = [plain_material(f"room_{i}", c, 0.85) for i, c in enumerate(ROOM_COLORS)]
    blinds = [plain_material(f"blind_{i}", c, 0.9) for i, c in enumerate(BLIND_COLORS)]
    infills = [
        _pbr(f"{n}_infill{i}", style.infill, tint=_scaled(style.infill_tint, g))
        for i, g in enumerate(INFILL_GAIN)
    ]
    facade = [
        _pbr(f"{n}_wall", style.wall, tint=style.wall_tint),
        _pbr(f"{n}_accent", style.accent, tint=style.accent_tint),
        _pbr(f"{n}_frame", (FRAME_TEX[0], FRAME_TEX[1]), metal=True, tint=style.frame_tint),
        _glass(f"{n}_glass", GLASS_UPPER_ALPHA),
        *rooms,
        *blinds,
        emissive_material("ceiling_light", CEILING.color, CEILING.strength),
        plain_material("shelf_wood", (0.16, 0.1, 0.06), 0.6),
        plain_material("counter", (0.42, 0.34, 0.26), 0.5),
        infills[0],
        _glass(f"{n}_glass_shop", GLASS_SHOP_ALPHA, 0.0),
        _pbr(f"{n}_plinth", style.accent, tint=_scaled(style.accent_tint, PLINTH_TINT[0])),
        *infills[1:],
        _glass(f"{n}_glass_thin", GLASS_THIN_ALPHA, 0.6),
        plain_material("blind_dark", DARK_BLIND, 0.9),
        plain_material("shop_wall", SHOP_WALL, 0.8),
        emissive_material("shop_light", SHOP.color, SHOP.strength),
        *[plain_material(f"goods_{i}", c, 0.6) for i, c in enumerate(GOODS_COLORS)],
    ]
    return FacadeMaterials(
        facade=facade,
        facade_tile={
            F_WALL: style.wall[1],
            F_INFILL: style.infill[1],
            F_INFILL1: style.infill[1],
            F_INFILL2: style.infill[1],
            F_INFILL3: style.infill[1],
            F_INFILL4: style.infill[1],
            F_ACCENT: style.accent[1],
            F_PLINTH: style.accent[1],
            F_FRAME: FRAME_TEX[1],
        },
    )


def build_ground_materials() -> GroundMaterials:
    return GroundMaterials(
        ground=[
            _pbr("asphalt", ASPHALT_TEX, tint=ASPHALT_TINT),
            pbr_material("sidewalk", sidewalk_maps()),
            _pbr("curb", CURB_TEX),
        ],
        ground_tile={G_ASPHALT: ASPHALT_TEX[1], G_WALK: WALK_TILE, G_CURB: CURB_TEX[1]},
    )
