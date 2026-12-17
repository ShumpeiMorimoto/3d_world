import math
from functools import cache

from your_package.bl.cove_plan import Plan, plan_cove
from your_package.bl.cove_terrain import WATER_Z
from your_package.bl.cove_types import SIZES, SOLID
from your_package.bl.footprint import Box
from your_package.bl.pose_picker import Obstacle, Pose, Scene, Shot, pick

BIG_ROCKS = frozenset({"rock_large", "sea_arch"})
OVERVIEW_LIFT = 48.0
SEA_LIFT = 2.5


def scene_from_plan(plan: Plan) -> Scene:
    solids: list[Obstacle] = []
    for it in plan.items:
        z = plan.z_of(it)
        top = z + SIZES[it.name][2]
        if it.name in SOLID or it.name in BIG_ROCKS:
            solids.append(Obstacle(it.box, top, z))

    @cache
    def ground(x: float, y: float) -> float:
        return max(plan.heights(round(x, 1), round(y, 1)), WATER_Z)

    return Scene(solids, ground)


def _item(plan: Plan, name: str):
    return next(i for i in plan.items if i.name == name)


def shots_for(plan: Plan) -> tuple[Shot, ...]:
    gate, bridge = _item(plan, "fort_gate"), _item(plan, "bridge_wood")
    tavern, galleon = _item(plan, "tavern"), _item(plan, "galleon")
    gz = plan.z_of(gate) + 5.0
    mx, my = bridge.x + (gate.x - bridge.x) * 0.55, bridge.y + (gate.y - bridge.y) * 0.55
    heading = math.degrees(math.atan2(gate.y - bridge.y, gate.x - bridge.x))
    return (
        Shot(
            "overview",
            (0.0, 52.0, 3.0),
            (Box(0.0, -70.0, 0.0, 12.0, 12.0),),
            26,
            90,
            150,
            aim=(0.0, 44.0, 0.0),
            lift=OVERVIEW_LIFT,
            perf=True,
        ),
        Shot(
            "pier",
            (galleon.x, galleon.y + 4.0, 9.0),
            (Box(15.0, 75.0, 0.0, 12.0, 10.0),),
            28,
            26,
            52,
        ),
        Shot(
            "village",
            (tavern.x, tavern.y, 5.0),
            (Box(-52.0, 70.0, 0.0, 18.0, 18.0),),
            28,
            28,
            52,
            perf=True,
        ),
        Shot(
            "fort",
            (gate.x, gate.y, gz),
            (Box(mx, my, heading, 24.0, 14.0),),
            28,
            16,
            45,
        ),
        Shot(
            "from_sea",
            (0.0, 64.0, 8.0),
            (Box(0.0, -10.0, 0.0, 14.0, 10.0),),
            40,
            45,
            80,
            aim=(0.0, 60.0, 13.0),
            lift=SEA_LIFT,
        ),
    )


def pick_cove_poses(plan: Plan | None = None) -> list[Pose]:
    plan = plan or plan_cove()
    scene = scene_from_plan(plan)
    return [pick(s, scene) for s in shots_for(plan)]
