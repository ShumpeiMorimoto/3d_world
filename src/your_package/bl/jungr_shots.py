import math

from your_package.bl.footprint import Box
from your_package.bl.jungr_jungle import CROWN, TRUNK
from your_package.bl.jungr_plan import Plan, plan_jungle
from your_package.bl.jungr_river import ROPE_Y
from your_package.bl.jungr_terrain import river_dx, river_x, water_half
from your_package.bl.jungr_types import CLIFFS, SIZES, SOLID, TREES
from your_package.bl.pose_picker import Obstacle, Pose, Scene, Shot, pick

PROPS = frozenset(
    {"altar", "stele", "mask_pillar", "stone_bowl", "glyph_block", "column_fallen", "tent_camp"}
)
RIVER_STEP = 6.0


def river_boxes() -> list[Box]:
    out = []
    y = -150.0
    while y < 150.0:
        w = 2.0 * (water_half(y) + 1.5)
        rot = math.degrees(math.atan2(1.0, -river_dx(y))) - 90.0
        out.append(Box(river_x(y), y + RIVER_STEP / 2, -rot + 0.0, w, RIVER_STEP + 1.0))
        y += RIVER_STEP
    return out


def scene_from_plan(plan: Plan) -> Scene:
    obs: list[Obstacle] = []
    for it in plan.items:
        z = plan.z_of(it)
        h = SIZES[it.name][2]
        if it.name in TREES:
            t = TRUNK[it.name]
            obs.append(Obstacle(Box(it.x, it.y, 0.0, 2 * t, 2 * t), z + h * 0.5, z, prop=True))
            c = CROWN[it.name]
            obs.append(Obstacle(Box(it.x, it.y, 0.0, 2 * c, 2 * c), z + h, z + h * 0.45))
        elif it.name in SOLID and it.name not in CLIFFS:
            obs.append(Obstacle(it.box, z + h, z, prop=it.name in PROPS))
        elif it.name in CLIFFS:
            obs.append(Obstacle(it.box, z + h, z))
    return Scene(obs, lambda x, y: plan.heights(round(x, 1), round(y, 1)), river_boxes())


def shots_for(plan: Plan) -> tuple[Shot, ...]:
    px, py = plan.pyramid.x, plan.pyramid.y
    cx, cy = plan.camp
    ry = ROPE_Y
    bx, by = river_x(ry), ry
    fx = river_x(80.0)
    return (
        Shot(
            "overview",
            (px, py - 8.0, 8.0),
            (Box(px, py - 125.0, 0.0, 70.0, 40.0),),
            24,
            95,
            160,
            aim=(px, py - 22.0, 2.0),
            lift=58.0,
            perf=True,
        ),
        Shot(
            "pyramid",
            (px, py, 9.0),
            (Box(0.0, -23.0, 0.0, 8.0, 22.0),),
            22,
            50,
            72,
            aim=(px, py, 8.0),
            prop_range=5.0,
            perf=True,
        ),
        Shot(
            "camp",
            (cx, cy, 1.4),
            (Box(cx, cy, 0.0, 44.0, 44.0),),
            24,
            9,
            15,
            aim=(cx, cy, 1.8),
            lift=1.2,
            prop_range=5.0,
        ),
        Shot(
            "river",
            (bx, by, 1.2),
            (Box(43.0, 54.0, 0.0, 14.0, 22.0),),
            26,
            12,
            36,
            aim=(fx - 2.0, 80.0, 4.0),
            prop_range=9.0,
        ),
        Shot(
            "ruins",
            (-43.0, 8.0, 3.0),
            (Box(0.0, 6.0, 0.0, 26.0, 20.0),),
            26,
            30,
            52,
            prop_range=9.0,
        ),
    )


def pick_poses(plan: Plan | None = None) -> list[Pose]:
    plan = plan or plan_jungle()
    scene = scene_from_plan(plan)
    return [pick(s, _local(scene, s)) for s in shots_for(plan)]


def _local(scene: Scene, shot: Shot) -> Scene:
    sx, sy, _ = shot.subject
    reach = shot.max_dist + 14.0
    near = [o for o in scene.obstacles if math.hypot(o.box.x - sx, o.box.y - sy) < reach]
    return Scene(near, scene.ground, scene.no_go)
