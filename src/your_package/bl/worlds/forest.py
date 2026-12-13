import bpy
import numpy as np

from your_package import polyhaven
from your_package.bl import camera, lighting, materials, terrain
from your_package.bl.fields import make_field
from your_package.bl.populate import ScatterSpec, populate
from your_package.bl.world_api import PlayerStart, WorldSetup

SIZE = 120.0
RES = 241
SEED = 7
GROUND = "forrest_ground_01"
HDRI = "forest_slope"
HDRI_ROTATION = 0.0
SUN_STRENGTH = 1.2
HDRI_STRENGTH = 0.8
EXPOSURE = -0.5
GROUND_TINT = (0.5, 0.52, 0.36)


def _path_x(y: np.ndarray | float) -> np.ndarray | float:
    return 7.0 * np.sin(np.asarray(y) / 22.0)


def _smooth(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def build() -> WorldSetup:
    ground = make_field(SIZE, RES, SEED, base_cells=3, octaves=5, lo=0.0, hi=6.0)
    ys, xs = np.mgrid[0:RES, 0:RES]
    gx = (xs / (RES - 1) - 0.5) * SIZE
    gy = (ys / (RES - 1) - 0.5) * SIZE
    near_path = 1.0 - _smooth(3.0, 14.0, np.abs(gx - _path_x(gy)))
    ground.values = ground.values * (1.0 - 0.8 * near_path)

    tex = polyhaven.ensure_texture(GROUND, ("Diffuse", "nor_gl", "Rough"), "2k")
    mat = materials.pbr_material(GROUND, tex, tint=GROUND_TINT)
    terrain.create_terrain("Terrain-col", ground, mat, uv_tile_m=6.0)

    forest_noise = make_field(SIZE, 129, SEED + 1, base_cells=4, octaves=4)

    def dist_path(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.abs(x - _path_x(y))

    def forest(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        patch = _smooth(0.35, 0.6, forest_noise.sample(x, y))
        return patch * _smooth(5.0, 13.0, dist_path(x, y))

    def understory(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 0.15 + 0.85 * _smooth(0.2, 0.6, forest_noise.sample(x, y)) * _smooth(
            2.0, 8.0, dist_path(x, y)
        )

    def everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.ones_like(x)

    def open_ground(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 0.3 + 0.7 * (1.0 - _smooth(0.4, 0.7, forest_noise.sample(x, y)))

    specs = [
        ScatterSpec(
            "fir_tall",
            "fir_tree_01",
            220,
            5.0,
            (0.9, 1.3),
            0.5,
            forest,
            sink=0.2,
            tilt_deg=1.5,
            max_tris=120_000,
        ),
        ScatterSpec(
            "fir_medium",
            "fir_sapling_medium",
            150,
            4.5,
            (0.9, 1.5),
            0.5,
            forest,
            sink=0.1,
            tilt_deg=2,
            max_tris=80_000,
        ),
        ScatterSpec(
            "fir_small",
            "fir_sapling",
            160,
            3.0,
            (1.2, 2.4),
            0.6,
            forest,
            sink=0.05,
            tilt_deg=3,
            max_tris=30_000,
        ),
        ScatterSpec(
            "pine_small",
            "pine_sapling_small",
            100,
            3.5,
            (1.2, 2.4),
            0.6,
            forest,
            sink=0.05,
            tilt_deg=3,
            max_tris=30_000,
        ),
        ScatterSpec("fern", "fern_02", 800, 1.0, (1.5, 2.6), 0.8, understory, max_tris=5_000),
        ScatterSpec(
            "grass",
            "grass_medium_01",
            3000,
            0.4,
            (2.5, 4.5),
            0.9,
            everywhere,
            max_tris=3_000,
            skip_variants=(3, 4, 8, 9, 10),
        ),
        ScatterSpec("shrub", "shrub_04", 100, 2.5, (1.0, 1.8), 0.7, understory, max_tris=20_000),
        ScatterSpec(
            "stump",
            "tree_stump_01",
            14,
            8.0,
            (0.9, 1.4),
            0.5,
            understory,
            sink=0.05,
            max_tris=20_000,
        ),
        ScatterSpec(
            "log",
            "dead_tree_trunk",
            10,
            8.0,
            (0.8, 1.3),
            0.4,
            understory,
            sink=0.05,
            max_tris=15_000,
        ),
        ScatterSpec(
            "rocks",
            "rock_moss_set_01",
            40,
            4.0,
            (0.6, 1.4),
            0.8,
            open_ground,
            sink=0.0,
            max_tris=8_000,
        ),
        ScatterSpec(
            "boulder",
            "boulder_01",
            16,
            7.0,
            (0.8, 1.6),
            0.8,
            open_ground,
            sink=0.2,
            max_tris=20_000,
        ),
    ]
    vegetation = bpy.data.collections.new("Vegetation")
    bpy.context.scene.collection.children.link(vegetation)
    placed = populate(specs, ground, vegetation, SEED + 2)
    print(f"[forest] placed {placed}")

    hdr = lighting.set_hdri(polyhaven.ensure_hdri(HDRI, "2k"), HDRI_STRENGTH, HDRI_ROTATION)
    lighting.add_sun(lighting.brightest_direction(hdr, HDRI_ROTATION), SUN_STRENGTH)

    def ground_z(x: float, y: float) -> float:
        return float(ground.sample(x, y))

    ey = -34.0
    ex = float(_path_x(ey))
    ty = 6.0
    eye = camera.add_camera(
        "eye",
        (ex, ey, ground_z(ex, ey) + 1.7),
        (float(_path_x(ty)), ty, ground_z(float(_path_x(ty)), ty) + 2.5),
        28.0,
    )
    ox, oy = -40.0, -58.0
    overview = camera.add_camera(
        "overview", (ox, oy, ground_z(ox, oy) + 30.0), (0.0, 8.0, ground_z(0, 8) + 2.0), 30.0
    )
    return WorldSetup(
        cameras={"eye": eye, "overview": overview},
        start=PlayerStart((ex, ey, ground_z(ex, ey)), (float(_path_x(ty)), ty)),
        exposure=EXPOSURE,
    )
