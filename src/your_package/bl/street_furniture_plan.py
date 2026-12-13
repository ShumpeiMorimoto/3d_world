import random

from your_package.bl.prop_item import Item, Wall

NEAR_Y = -3.0
FAR_Y = -12.4
EAST_X = 27.25
NEAR_SEGMENTS = ((-30.0, 25.0), (38.5, 62.0))
FAR_SEGMENT = (-50.0, 75.0)
EAST_Y = (4.5, 15.0)
CAR_NEAR_Y = -4.9
CAR_FAR_Y = -10.5
DOOR_CLEAR = 1.7


def _row(rng: random.Random, lo: float, hi: float, step: tuple[float, float]) -> list[float]:
    out: list[float] = []
    x = lo + rng.uniform(0.0, step[0])
    while x < hi:
        out.append(x)
        x += rng.uniform(*step)
    return out


def _door_xs(south_walls: list[Wall]) -> list[float]:
    return [
        w.point(w.bay_center_u(i), 0.0)[0]
        for w in south_walls
        for i, kind in enumerate(w.ground)
        if kind in ("entrance", "shop_door")
    ]


def _trees(
    rng: random.Random, doors: list[float], keep_clear: list[tuple[float, float]]
) -> list[Item]:
    spots: list[tuple[float, float]] = []
    for lo, hi in NEAR_SEGMENTS:
        spots += [(x, NEAR_Y) for x in _row(rng, lo, hi, (8.0, 12.0))]
    spots += [(EAST_X, y) for y in _row(rng, *EAST_Y, (8.0, 11.0))]
    spots += [(x, FAR_Y) for x in _row(rng, *FAR_SEGMENT, (8.0, 12.0))]
    out: list[Item] = []
    for x, y in spots:
        if y == NEAR_Y and any(abs(x - d) < DOOR_CLEAR for d in doors):
            continue
        if any(abs(x - cx) < 2.5 and abs(y - cy) < 4.0 for cx, cy in keep_clear):
            continue
        yaw, scale = rng.uniform(0, 360), rng.uniform(0.85, 1.15)
        out.append(Item("tree", x, y + rng.uniform(-0.03, 0.03), yaw, scale=scale))
    return out


def _lamps(rng: random.Random, trees: list[Item]) -> list[Item]:
    out: list[Item] = []

    def add(x: float, y: float, yaw: float) -> None:
        for t in trees:
            if abs(t.x - x) < 2.2 and abs(t.y - y) < 2.5:
                x += 2.6
        out.append(Item("lamp", x, y, yaw))

    for lo, hi in NEAR_SEGMENTS:
        for x in _row(rng, lo, hi, (25.0, 30.0)):
            add(x, NEAR_Y - 0.15, 0.0)
    for x in _row(rng, *FAR_SEGMENT, (25.0, 30.0)):
        add(x, FAR_Y + 0.1, 180.0)
    add(EAST_X + 0.15, 10.0, 90.0)
    return out


def _street_objects(rng: random.Random, trees: list[Item]) -> list[Item]:
    near = [t for t in trees if abs(t.y - NEAR_Y) < 0.1]
    far = [t for t in trees if abs(t.y - FAR_Y) < 0.1]
    out: list[Item] = [
        Item("hydrant", 6.8, NEAR_Y - 0.1, 0.0),
        Item("hydrant", EAST_X, 12.2, 90.0),
        Item("trash", 14.4, NEAR_Y - 0.15, 0.0),
        Item("trash", -9.6, NEAR_Y - 0.15, 0.0),
        Item("trash", 25.4, 6.0, 90.0),
        Item("utility_box", 31.0, FAR_Y + 0.2, 180.0),
        Item("postbox", 25.9, -1.45, 0.0),
    ]
    for x in (21.3, 22.5, 23.7):
        out.append(Item("bollard", x + rng.uniform(-0.04, 0.04), NEAR_Y - 0.05))
    for t in near[1:3]:
        out.append(Item("bench", t.x + 2.6, NEAR_Y - 0.05, 180.0 + rng.uniform(-3, 3)))
    for t in far[2:4]:
        out.append(Item("bench", t.x + 2.5, FAR_Y - 0.55, 180.0 + rng.uniform(-3, 3)))
    out.append(Item("trash", far[3].x + 3.8, FAR_Y - 0.3, 180.0))
    out.append(Item("bench", EAST_X - 0.05, 8.0, 270.0))
    return out


def _cars(rng: random.Random) -> list[Item]:
    xs = (
        -14.0 + rng.uniform(-0.5, 0.5),
        -1.5 + rng.uniform(-0.5, 0.5),
        18.0 + rng.uniform(-0.3, 0.3),
    )
    out = [
        Item("car_sedan", x, CAR_NEAR_Y + rng.uniform(-0.06, 0.06), 90.0, surface="road")
        for x in xs
    ]
    out.append(Item("car_sedan", -8.0, CAR_FAR_Y, -90.0, surface="road"))
    return out


def _cones() -> list[Item]:
    return [
        Item("traffic_cone", 11.9, -4.75, 0.0, surface="road"),
        Item("traffic_cone", 14.3, -5.95, 40.0, surface="road"),
        Item("traffic_cone", 13.3, -4.3, 10.0, surface="road"),
    ]


def plan_street_furniture(
    seed: int, south_walls: list[Wall], keep_clear: list[tuple[float, float]]
) -> list[Item]:
    rng = random.Random(seed)
    trees = _trees(rng, _door_xs(south_walls), keep_clear)
    return trees + _lamps(rng, trees) + _street_objects(rng, trees) + _cars(rng) + _cones()
