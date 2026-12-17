from your_package.bl.footprint import Box
from your_package.bl.neocity_plan import Plan, plan_neocity
from your_package.bl.neocity_props import TRACK_Z
from your_package.bl.neocity_types import CROWNS, SIZES, Item
from your_package.bl.pose_picker import Obstacle, Pose, Scene, Shot, person_obstacle, pick

OVERHEAD = {"track_span": 6.6, "skywalk": 4.6, "gate_arch": 6.5}
CANOPY = {"street_tree": 2.4}
SKIP = frozenset({"drone", "roof_green", "solar_panel", "antenna", "maglev_car"})
THIN = frozenset(
    {"street_lamp", "sign_board", "terminal", "vending_machine", "charging_stand", "trash_bin"}
)
THIN_RANGE = 12.0
SHOTS = (
    Shot(
        "street_view",
        (72.0, 0.0, 10.0),
        (
            Box(-20.0, 12.4, 0.0, 120.0, 3.0),
            Box(-20.0, -12.4, 0.0, 120.0, 3.0),
        ),
        26,
        40,
        100,
        bearing_deg=180,
        perf=True,
        thin_range=THIN_RANGE,
    ),
    Shot(
        "plaza",
        (0.0, -38.5, 2.5),
        (Box(0.0, -17.0, 0.0, 40.0, 3.0),),
        26,
        14,
        26,
        bearing_deg=90,
        aim=(0.0, -50.0, 6.0),
        thin_range=THIN_RANGE,
    ),
    Shot(
        "rail_station",
        (80.0, 0.0, 1.5),
        (Box(40.0, 12.4, 0.0, 90.0, 3.0), Box(40.0, -12.4, 0.0, 90.0, 3.0)),
        30,
        20,
        70,
        bearing_deg=180,
        aim=(80.0, 0.0, 8.0),
        thin_range=14.0,
    ),
    Shot(
        "overview",
        (25.0, -22.0, 4.0),
        (Box(-70.0, 6.0, 0.0, 40.0, 3.0), Box(-70.0, -6.0, 0.0, 40.0, 3.0)),
        24,
        90,
        140,
        bearing_deg=180,
        lift=22.0,
        thin_range=THIN_RANGE,
    ),
)


def _obstacle(it: Item) -> Obstacle:
    return Obstacle(
        it.box,
        it.height,
        OVERHEAD.get(it.name, CANOPY.get(it.name, it.z)),
        crown=it.name in CROWNS,
        thin=it.name in THIN,
    )


def scene_from_plan(plan: Plan) -> Scene:
    solids = [_obstacle(i) for i in plan.items if i.name not in SKIP]
    solids += [
        Obstacle(i.box, TRACK_Z + 3.7, TRACK_Z, False) for i in plan.items if i.name == "maglev_car"
    ]
    solids += [person_obstacle(p.x, p.y) for p in plan.people]
    return Scene(solids, lambda x, y: 0.0)


def shopfront_shot(plan: Plan) -> Shot:
    shops = [i for i in plan.items if i.row == "avS" and i.name in ("shop_a", "shop_b")]
    shop = min(shops, key=lambda i: abs(i.x - 75.0))
    return Shot(
        "shopfront",
        (shop.x, shop.y + SIZES[shop.name][1] / 2 - 1.0, 3.2),
        (Box(shop.x, -7.5, 0.0, 44.0, 3.0),),
        28,
        14,
        28,
        bearing_deg=20,
        thin_range=THIN_RANGE,
    )


def pick_neocity_poses(plan: Plan | None = None) -> list[Pose]:
    plan = plan or plan_neocity()
    scene = scene_from_plan(plan)
    shots = (*SHOTS[:3], shopfront_shot(plan), SHOTS[3])
    return [pick(shot, scene) for shot in shots]
