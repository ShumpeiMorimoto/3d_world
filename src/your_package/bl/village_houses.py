from dataclasses import dataclass

CELL = 2.4
DEPTH = 2
FRONT_X = 0.95


@dataclass(frozen=True)
class HouseType:
    name: str
    width: int
    floors: int
    high_roof: bool
    lower_wood: bool


@dataclass(frozen=True)
class Part:
    name: str
    x: float
    y: float
    z: float
    rot_deg: float


HOUSE_TYPES = (
    HouseType("hut", 2, 1, False, True),
    HouseType("cottage", 3, 1, False, False),
    HouseType("longhouse", 4, 1, True, True),
    HouseType("townhouse", 3, 2, False, False),
    HouseType("tall", 4, 2, True, False),
    HouseType("hall", 5, 2, True, True),
    HouseType("inn", 4, 2, False, True),
)


def footprint(t: HouseType) -> tuple[float, float]:
    return DEPTH * CELL, t.width * CELL


def door_lateral(t: HouseType) -> float:
    return (t.width // 2 - t.width / 2 + 0.5) * CELL


def _prefix(t: HouseType, floor: int) -> str:
    return "wall-wood" if (t.lower_wood or floor > 0) else "wall"


def _wall_name(t: HouseType, floor: int, side: str, i: int, j: int) -> str:
    base = _prefix(t, floor)
    if side == "front":
        if floor == 0 and j == t.width // 2:
            return f"{base}-door"
        if (j + floor) % 2 == 0:
            return f"{base}-window-shutters"
        return f"{base}-window-small" if floor == 0 else f"{base}-window-glass"
    if side == "back":
        return f"{base}-window-small" if (j + floor) % 2 == 0 else base
    return f"{base}-window-stone" if (i + floor) % 2 == 0 else base


def _walls(t: HouseType) -> list[Part]:
    parts: list[Part] = []
    for f in range(t.floors):
        for j in range(t.width):
            cy = j - t.width / 2 + 0.5
            parts.append(Part(_wall_name(t, f, "front", 1, j), 0.5, cy, f, 0.0))
            parts.append(Part(_wall_name(t, f, "back", 0, j), -0.5, cy, f, 180.0))
        for i in range(DEPTH):
            cx = i - DEPTH / 2 + 0.5
            parts.append(Part(_wall_name(t, f, "side", i, 0), cx, t.width / 2 - 0.5, f, 90.0))
            parts.append(Part(_wall_name(t, f, "side", i, 1), cx, -t.width / 2 + 0.5, f, 270.0))
    return parts


def _roof(t: HouseType) -> list[Part]:
    mid = "roof-high" if t.high_roof else "roof"
    left, right = f"{mid}-left", f"{mid}-right"
    parts: list[Part] = []
    for j in range(t.width):
        cy = j - t.width / 2 + 0.5
        last, first = j == t.width - 1, j == 0
        a = left if last else right if first else mid
        b = right if last else left if first else mid
        parts.append(Part(a, -0.5, cy, t.floors, 0.0))
        parts.append(Part(b, 0.5, cy, t.floors, 180.0))
    return parts


def house_parts(t: HouseType) -> list[Part]:
    return _walls(t) + _roof(t)
