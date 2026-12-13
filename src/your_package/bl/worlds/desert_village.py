import bpy
import numpy as np

from your_package import polyhaven
from your_package.bl import (
    buildings,
    camera,
    lighting,
    materials,
    plaza_props,
    simple_materials,
    terrain,
    terrain_tint,
)
from your_package.bl.fields import Field2D, make_field
from your_package.bl.populate import ScatterSpec, populate
from your_package.bl.village_layout import Plot, distance_to_plots, make_plots
from your_package.bl.world_api import PlayerStart, WorldSetup

SIZE = 400.0
RES = 401
SEED = 11
PLAZA_R = 10.0
GROUND = "sand_01"
HDRI = "goegap"
SUN_STRENGTH = 4.0
HDRI_STRENGTH = 1.0
EXPOSURE = -0.5
WALL_SETS = (
    ("clay_plaster", (0.9, 0.84, 0.76), 1.5),
    ("clay_plaster", (0.76, 0.7, 0.62), 1.5),
    ("clay_block_wall", (0.95, 0.9, 0.84), 1.4),
)
WOOD = "brown_planks_03"


def _smooth(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _terrain(plots: list[Plot]) -> Field2D:
    dunes = make_field(SIZE, RES, SEED, base_cells=3, octaves=4, lo=0.0, hi=16.0)
    flat = make_field(SIZE, RES, SEED + 3, base_cells=40, octaves=2, lo=-0.08, hi=0.08)
    axis = (np.arange(RES) / (RES - 1) - 0.5) * SIZE
    xs, ys = np.meshgrid(axis, axis)
    mask = 1.0 - _smooth(34.0, 64.0, np.hypot(xs, ys))
    dunes.values = dunes.values * (1.0 - mask) + flat.values * mask
    tex = polyhaven.ensure_texture(GROUND, ("Diffuse", "nor_gl", "Rough"), "2k")
    mat = materials.pbr_material(GROUND, tex, tint=(0.8, 0.66, 0.5), vertex_color=True)
    obj = terrain.create_terrain("Terrain-col", dunes, mat, uv_tile_m=4.0)
    macro = make_field(SIZE, 129, SEED + 5, base_cells=6, octaves=3)

    def tint(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        r = np.hypot(x, y)
        worn = 1.0 - _smooth(PLAZA_R + 1.0, PLAZA_R + 5.0, r)
        street = (1.0 - _smooth(2.0, 4.5, np.abs(y))) * (1.0 - _smooth(30.0, 55.0, r))
        walls = 1.0 - _smooth(1.5, 5.0, distance_to_plots(x, y, plots))
        pack = np.clip(np.maximum.reduce([worn, street * 0.8, walls * 0.6]), 0, 1)
        k = 1.0 - 0.42 * pack
        var = 0.85 + 0.3 * macro.sample(x, y)
        base = np.stack([k * var, k * var * 0.96, k * var * 0.9], axis=-1)
        return np.clip(base, 0.0, 1.0)

    terrain_tint.add_vertex_tint(obj, dunes, tint)
    return dunes


def build() -> WorldSetup:
    rng = np.random.default_rng(SEED)
    plots = make_plots(rng, 16, PLAZA_R, 42.0)
    ground = _terrain(plots)
    print(f"[desert_village] buildings={len(plots)}")

    wall_mats = []
    for i, (tex_id, tint, tile) in enumerate(WALL_SETS):
        maps = polyhaven.ensure_texture(tex_id, ("Diffuse", "nor_gl", "Rough"), "2k")
        wall_mats.append((materials.pbr_material(f"wall{i}_{tex_id}", maps, tint=tint), tile))
    wood_maps = polyhaven.ensure_texture(WOOD, ("Diffuse", "nor_gl", "Rough"), "2k")
    wood = materials.pbr_material(WOOD, wood_maps, tint=(0.8, 0.74, 0.66))

    coll = bpy.data.collections.new("Buildings")
    bpy.context.scene.collection.children.link(coll)
    for i, plot in enumerate(plots):
        wall, tile = wall_mats[int(rng.integers(len(wall_mats)))]
        buildings.build_building(
            f"Building{i:02d}-col", plot, rng, [wall, wood], {0: tile, 1: 1.2}, coll, 0.0
        )

    def near_walls(lo: float, hi: float, p: float):
        def density(x: np.ndarray, y: np.ndarray) -> np.ndarray:
            d = distance_to_plots(x, y, plots)
            r = np.hypot(x, y)
            return p * ((d > lo) & (d < hi) & (r > PLAZA_R - 2)).astype(float)

        return density

    def wild(r0: float, r1: float, p: float):
        def density(x: np.ndarray, y: np.ndarray) -> np.ndarray:
            r = np.hypot(x, y)
            d = distance_to_plots(x, y, plots)
            return p * _smooth(r0, r1, r) * (d > 2.0)

        return density

    specs = [
        ScatterSpec(
            "barrels",
            "wooden_barrels_01",
            6,
            4.0,
            (0.9, 1.1),
            0.3,
            near_walls(0.6, 2.0, 0.4),
            min_height=0.5,
        ),
        ScatterSpec("barrel", "barrel_03", 9, 2.5, (0.9, 1.1), 0.3, near_walls(0.5, 1.6, 0.5)),
        ScatterSpec(
            "crate_a", "wooden_crate_01", 9, 2.0, (0.9, 1.2), 0.3, near_walls(0.5, 1.8, 0.5)
        ),
        ScatterSpec(
            "crate_b", "wooden_crate_02", 7, 2.0, (0.9, 1.2), 0.3, near_walls(0.5, 1.8, 0.5)
        ),
        ScatterSpec(
            "vase_a", "ceramic_vase_02", 8, 2.0, (0.9, 1.3), 0.3, near_walls(0.4, 1.4, 0.5)
        ),
        ScatterSpec(
            "vase_b", "ceramic_vase_04", 8, 2.0, (0.9, 1.3), 0.3, near_walls(0.4, 1.4, 0.5)
        ),
        ScatterSpec(
            "basket", "wicker_basket_01", 8, 2.0, (0.9, 1.2), 0.3, near_walls(0.4, 1.6, 0.5)
        ),
        ScatterSpec(
            "bucket", "wooden_bucket_01", 6, 2.5, (0.9, 1.1), 0.3, near_walls(0.4, 1.6, 0.5)
        ),
        ScatterSpec("stool", "wooden_stool_02", 5, 3.0, (0.9, 1.1), 0.3, near_walls(0.6, 2.2, 0.4)),
        ScatterSpec(
            "planter", "planter_pot_clay", 6, 3.0, (0.9, 1.2), 0.3, near_walls(0.4, 1.4, 0.4)
        ),
        ScatterSpec(
            "boulder_a",
            "namaqualand_boulder_02",
            40,
            8.0,
            (0.8, 2.0),
            0.9,
            wild(36, 70, 0.4),
            sink=0.2,
            max_tris=6_000,
        ),
        ScatterSpec(
            "boulder_b",
            "namaqualand_boulder_05",
            30,
            8.0,
            (0.8, 2.0),
            0.9,
            wild(36, 70, 0.4),
            sink=0.2,
            max_tris=6_000,
        ),
        ScatterSpec(
            "quiver",
            "quiver_tree_01",
            14,
            14.0,
            (0.9, 1.4),
            0.5,
            wild(42, 90, 0.3),
            sink=0.1,
            max_tris=12_000,
        ),
        ScatterSpec(
            "quiver2",
            "quiver_tree_02",
            10,
            14.0,
            (0.9, 1.4),
            0.5,
            wild(42, 90, 0.3),
            sink=0.1,
            max_tris=12_000,
        ),
        ScatterSpec(
            "trunk",
            "dead_quiver_trunk",
            8,
            12.0,
            (0.9, 1.3),
            0.5,
            wild(30, 80, 0.3),
            sink=0.05,
            max_tris=20_000,
        ),
        ScatterSpec(
            "succ",
            "cheiridopsis_succulent",
            90,
            2.5,
            (1.2, 2.2),
            0.7,
            wild(30, 80, 0.6),
            max_tris=2_500,
        ),
        ScatterSpec(
            "succ2",
            "leipoldtia_schultzei",
            90,
            2.5,
            (1.2, 2.2),
            0.7,
            wild(30, 80, 0.6),
            max_tris=2_500,
        ),
    ]
    for p in plots:
        data = bpy.data.lights.new("interior", "POINT")
        data.energy = 60.0
        data.shadow_soft_size = 0.3
        light = bpy.data.objects.new("interior", data)
        light.location = (p.x, p.y, 1.8)
        bpy.context.scene.collection.objects.link(light)
    cloth = [
        simple_materials.plain_material(f"cloth{i}", c, 0.9)
        for i, c in enumerate([(0.5, 0.1, 0.07), (0.75, 0.6, 0.3), (0.16, 0.3, 0.42)])
    ]
    plaza_coll = bpy.data.collections.new("Plaza")
    bpy.context.scene.collection.children.link(plaza_coll)
    plaza_tiles = {0: 1.4, 1: 1.2}
    plaza_props.build_plaza(
        "Plaza-col",
        [wall_mats[2][0], wood, *cloth],
        plaza_tiles,
        plaza_coll,
        (65.0, 205.0, 295.0),
        6.0,
    )
    props = bpy.data.collections.new("Props")
    bpy.context.scene.collection.children.link(props)
    placed = populate(specs, ground, props, SEED + 2)
    print(f"[desert_village] placed {placed}")

    hdr = lighting.set_hdri(polyhaven.ensure_hdri(HDRI, "2k"), HDRI_STRENGTH, 0.0)
    lighting.add_sun(lighting.brightest_direction(hdr, 0.0), SUN_STRENGTH)

    def gz(x: float, y: float) -> float:
        return float(ground.sample(x, y))

    street = camera.add_camera("street", (-30.0, -1.0, gz(-30, -1) + 1.7), (0.0, 0.5, 2.2), 26.0)
    overview = camera.add_camera("overview", (-34.0, -40.0, 24.0), (2.0, 2.0, 1.5), 30.0)
    near = min(plots, key=lambda p: np.hypot(p.x, p.y))
    fx, fy = -np.sin(near.rot), np.cos(near.rot)
    cx, cy = near.x + fx * (near.d / 2 + 7.0), near.y + fy * (near.d / 2 + 7.0)
    detail = camera.add_camera("detail", (cx, cy, 1.7), (near.x, near.y, 1.6), 30.0)
    return WorldSetup(
        cameras={"street": street, "overview": overview, "detail": detail},
        start=PlayerStart((-3.5, 3.5, gz(-3.5, 3.5)), (0.0, 0.0)),
        exposure=EXPOSURE,
    )
