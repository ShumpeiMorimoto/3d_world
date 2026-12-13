import bpy

from your_package import polyhaven
from your_package.bl import (
    camera,
    control_room_kit,
    corridor_kit,
    lights,
    materials,
    simple_materials,
)
from your_package.bl.interior_kit import Mats
from your_package.bl.world_api import PlayerStart, WorldSetup

EXPOSURE = 0.4
WARM = (1.0, 0.9, 0.78)
CYAN = (0.3, 0.8, 1.0)
MAPS = ("Diffuse", "nor_gl", "Rough", "Metal")


def _tex(
    name: str,
    asset: str,
    tint: tuple[float, float, float] | None = None,
    maps: tuple[str, ...] = MAPS,
):
    return materials.pbr_material(name, polyhaven.ensure_texture(asset, maps, "2k"), tint=tint)


def _mats() -> Mats:
    pm = simple_materials.plain_material
    em = simple_materials.emissive_material
    return Mats(
        wall=_tex("wall", "metal_plate_02", (0.9, 0.95, 1.0)),
        floor=_tex("floor", "metal_plate"),
        panel=_tex("panel", "blue_metal_plate", (0.8, 0.9, 1.0), MAPS[:3]),
        dark=pm("dark_metal", (0.04, 0.045, 0.05), 0.4, 0.9),
        pipe=pm("pipe_metal", (0.45, 0.47, 0.5), 0.35, 1.0),
        red=pm("pipe_red", (0.45, 0.06, 0.04), 0.5, 0.3),
        yellow=pm("hazard_yellow", (0.75, 0.55, 0.05), 0.5, 0.2),
        black=pm("rubber_black", (0.015, 0.015, 0.017), 0.85, 0.0),
        cyan=em("glow_cyan", (0.1, 0.65, 1.0), 6.0),
        white=em("glow_white", (1.0, 0.88, 0.7), 14.0),
        amber=em("glow_amber", (1.0, 0.4, 0.05), 6.0),
        green=em("glow_green", (0.1, 1.0, 0.3), 6.0),
        blue=em("glow_blue", (0.08, 0.2, 1.0), 3.0),
        scr_cyan=em("screen_cyan", (0.02, 0.35, 0.6), 1.1),
        scr_blue=em("screen_blue", (0.02, 0.06, 0.4), 1.1),
        scr_amber=em("screen_amber", (0.6, 0.18, 0.02), 1.0),
        scr_white=em("screen_white", (0.5, 0.65, 0.7), 0.9),
    )


def build() -> WorldSetup:
    lights.set_dark_world()
    m = _mats()
    coll = bpy.data.collections.new("Interior")
    bpy.context.scene.collection.children.link(coll)
    corridor_kit.build_corridor(m, coll)
    control_room_kit.build_control_room(m, coll, corridor_kit.L, corridor_kit.H)

    for i in range(0, corridor_kit.N, 2):
        lights.add_point(
            f"corridor_{i}", (corridor_kit.PITCH * (i + 0.5), 0.0, 3.0), 90.0, WARM, 0.15
        )
    lights.add_point("hatch", (1.0, 0.0, 1.1), 60.0, (1.0, 0.45, 0.15), 0.2)
    for x in (32.25, 41.25, 45.75):
        for y in (-4.5, 4.5):
            lights.add_spot(f"room_{x}_{y}", (x, y, 6.3), (x, y * 0.6, 0.0), 700.0, WARM, 75.0, 0.5)
    lights.add_spot("aisle", (36.75, 0.0, 6.3), (36.75, 0.0, 0.0), 500.0, WARM, 75.0, 0.5)
    for y in (-6.6, 0.0, 6.6):
        lights.add_point(f"screen_{y}", (48.5, y, 3.5), 180.0, CYAN, 0.3)
    lights.add_point("center", (46.5, 0.0, 2.2), 150.0, CYAN, 0.3)

    corridor = camera.add_camera("corridor", (1.0, 0.0, 1.65), (27.0, 0.0, 1.5), 22.0)
    room = camera.add_camera("room", (30.2, -6.5, 1.7), (43.0, 1.5, 2.0), 22.0)
    return WorldSetup(
        cameras={"corridor": corridor, "room": room},
        start=PlayerStart((1.0, 0.0, 0.0), (27.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
    )
