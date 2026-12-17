from your_package.bl import wafuu_terrain as terrain
from your_package.bl.footprint import Box
from your_package.bl.pose_picker import (
    Obstacle,
    Pose,
    Scene,
    Shot,
    person_obstacle,
    pick,
)
from your_package.bl.wafuu_plan import Plan, plan_wafuu_town
from your_package.bl.wafuu_types import SIZES, Item

HEIGHTS: dict[str, float] = {
    "machiya_a": 7.1,
    "machiya_b": 7.2,
    "machiya_c": 4.8,
    "kura": 5.8,
    "chaya": 4.6,
    "haiden": 5.8,
    "hokora": 1.9,
    "hinomi": 8.5,
    "nagayamon": 5.3,
    "itabei": 2.0,
    "shirakabe_hei": 2.4,
    "ishigaki": 2.4,
    "ido": 2.4,
    "chozuya": 3.0,
    "torii": 3.9,
    "ishidourou": 1.9,
    "nobori": 2.8,
    "yatai": 2.4,
    "nodategasa": 2.2,
    "andon": 1.1,
    "chochin": 1.9,
    "taru": 0.8,
    "matsu": 4.4,
    "sakura": 4.4,
    "takegaki": 1.6,
    "uekomi": 1.2,
    "ema_kake": 2.4,
    "saisenbako": 0.9,
}
RIVER = Box(terrain.RIVER_X, 0.0, 0.0, 2 * (terrain.RIVER_HALF + terrain.BANK), 60.0)
SHOTS = (
    Shot(
        "street_view",
        (20.0, 0.0, 2.5),
        (Box(-16.0, 0.0, 0.0, 70.0, 4.4),),
        26,
        30,
        66,
        bearing_deg=180,
        perf=True,
    ),
    Shot(
        "bridge_torii",
        (32.0, 0.0, 3.0),
        (Box(11.0, 0.0, 0.0, 18.0, 4.4),),
        26,
        12,
        24,
        180,
        width=5.2,
    ),
    Shot("precinct", (72.0, 0.0, 3.6), (Box(56.0, 0.0, 0.0, 24.0, 4.4),), 26, 14, 30, 180),
    Shot("people_stall", (1.7, 2.6, 1.3), (Box(-6.0, 0.0, 0.0, 40.0, 4.4),), 34, 5, 12, 0),
    Shot("court", (62.0, 9.0, 1.5), (Box(56.0, 0.0, 0.0, 24.0, 4.4),), 26, 8, 24, 0),
    Shot(
        "outskirts",
        (-30.0, 0.0, 5.5),
        (Box(-80.0, 0.0, 0.0, 24.0, 60.0),),
        26,
        38,
        62,
        180,
        crown_clear=6.0,
    ),
)


def _obstacle(it: Item) -> Obstacle:
    w, d = SIZES[it.name]
    base = terrain.height(it.x, it.y) + it.z
    box = Box(it.x, it.y, it.rot_deg, w * it.scale, d * it.scale)
    return Obstacle(
        box, base + HEIGHTS[it.name] * it.scale, base, crown=it.name in ("matsu", "sakura")
    )


def scene_from_plan(plan: Plan) -> Scene:
    solids = [_obstacle(it) for it in plan.items if it.name in HEIGHTS]
    solids += [person_obstacle(p.x, p.y) for p in plan.people]
    return Scene(solids, terrain.height, (RIVER,))


def pick_wafuu_poses(plan: Plan | None = None) -> list[Pose]:
    scene = scene_from_plan(plan or plan_wafuu_town())
    return [pick(shot, scene) for shot in SHOTS]
