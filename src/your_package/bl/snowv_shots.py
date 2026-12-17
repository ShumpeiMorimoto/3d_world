import math
from functools import cache

from your_package.bl.footprint import Box
from your_package.bl.pose_picker import Obstacle, Pose, Scene, Shot, pick
from your_package.bl.snowv_plan import Plan, plan_snow
from your_package.bl.snowv_terrain import river_dist, spine
from your_package.bl.snowv_types import BRIDGES, CLIFFS, LINEAR, PEAKS, SIZES, SOLID, TREES

OVERVIEW_LIFT = 30.0
NEAR_TREE_Y = 112.0
NEAR_TREE_RIVER = 80.0
LOW_PROPS = frozenset(
    {
        "snow_pile",
        "ice_block",
        "stairs_slope",
        "gondola",
        "bench",
        "barrel",
        "crate",
        "woodpile",
        "snowman",
        "ski_rack",
        "sled_cargo",
        "sleigh_horse",
        "axe_stump",
        "mailbox",
        "waypost",
        "lantern_post",
    }
)
PROPS = frozenset(SIZES) - PEAKS - CLIFFS - LINEAR - BRIDGES - (TREES - {"bare_tree"}) - LOW_PROPS
FORE_RANGE = 16.0


def scene_from_plan(plan: Plan) -> Scene:
    solids: list[Obstacle] = []
    for it in plan.items:
        z = plan.z_of(it)
        top = z + SIZES[it.name][2]
        if it.name in PROPS:
            solids.append(Obstacle(it.box, top, z, prop=True))
        if it.name in SOLID or it.name == "rock_large":
            solids.append(Obstacle(it.box, top, z))
        elif (
            it.name in TREES
            and abs(it.y) < NEAR_TREE_Y
            and river_dist(it.x, it.y) < NEAR_TREE_RIVER
        ):
            solids.append(Obstacle(it.box, top, z, crown=True))

    @cache
    def ground(x: float, y: float) -> float:
        return plan.heights(round(x, 1), round(y, 1))

    return Scene(solids, ground)


def _item(plan: Plan, name: str):
    return next(i for i in plan.items if i.name == name)


def shots_for(plan: Plan) -> tuple[Shot, ...]:
    c = plan.plaza
    inn = _item(plan, "inn")
    inn_c = (inn.x, inn.y, plan.z_of(inn) + 4.0)
    stone, chapel = _item(plan, "bridge_stone"), _item(plan, "chapel")
    station, pylon = plan.ropeway.station, plan.ropeway.pylons[1]
    sx, sy = spine(-108.0)
    vx, vy = spine(-30.0)
    cx, cy = spine(chapel.y - 30.0)
    rot = math.radians(stone.rot_deg)
    ex, ey = stone.x + 15.0 * math.cos(rot) + 6.0, stone.y - 22.0
    return (
        Shot(
            "overview",
            (c[0] - 5.0, c[1] + 10.0, 3.0),
            (Box(sx + 6.0, sy, 0.0, 26.0, 10.0),),
            26,
            72,
            120,
            aim=(c[0] - 4.0, c[1] + 4.0, 0.0),
            lift=OVERVIEW_LIFT,
            perf=True,
        ),
        Shot(
            "village",
            inn_c,
            (Box(vx, vy, 0.0, 12.0, 14.0),),
            40,
            34,
            70,
            perf=True,
        ),
        Shot(
            "bridge",
            (stone.x, stone.y, stone.z + 1.5 if stone.z else 1.5),
            (Box(ex + 8.0, ey + 6.0, 0.0, 60.0, 30.0),),
            35,
            20,
            60,
            lift=2.5,
            crown_clear=7.0,
            prop_range=FORE_RANGE,
        ),
        Shot(
            "ropeway",
            (pylon.x - 10.0, pylon.y, plan.heights(pylon.x, pylon.y) + 9.0),
            (Box(station.x + 24.0, station.y - 44.0, 0.0, 34.0, 18.0),),
            28,
            48,
            85,
        ),
        Shot(
            "chapel",
            (chapel.x, chapel.y, plan.z_of(chapel) + 8.0),
            (Box(chapel.x + 4.0, chapel.y - 42.0, 0.0, 44.0, 26.0),),
            28,
            28,
            70,
            prop_range=7.0,
        ),
    )


def pick_snow_poses(plan: Plan | None = None) -> list[Pose]:
    plan = plan or plan_snow()
    scene = scene_from_plan(plan)
    return [pick(s, scene) for s in shots_for(plan)]
