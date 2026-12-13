from dataclasses import dataclass

from your_package.bl.facade_layers import (
    BAY_W,
    COPING_H,
    DEEP_ROOM_DEPTH,
    FLOOR_H,
    PARAPET_H,
    PIER_W,
    PLINTH_H,
    SHOP_TRANSOM_V,
    SIGN_BAND,
    UPPER_ROOM_DEPTH,
)

GROUND_KINDS = ("shop", "shop_door", "entrance", "solid", "blank")
UPPER_KINDS = ("ribbon", "pair", "sill_wall", "single", "tall", "solid", "blank")
UPPER_H = 3.5
CORNER_NEAR_BAYS = 2


@dataclass(frozen=True)
class Opening:
    u0: float
    u1: float
    v0: float
    v1: float
    cols: int
    transoms: tuple[float, ...]
    parapet: float = 0.0


@dataclass(frozen=True)
class FacePlan:
    name: str
    bays: int
    ground: tuple[str, ...]
    upper: tuple[tuple[str, ...], ...]
    corner_end: int | None
    cornice: bool = True

    @property
    def floors(self) -> int:
        return len(self.upper) + 1


def floor_heights(floors: int = len(FLOOR_H)) -> list[float]:
    return [FLOOR_H[0]] + [UPPER_H] * (floors - 1)


def floor_bounds(floors: int = len(FLOOR_H)) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    z = 0.0
    for h in floor_heights(floors):
        out.append((z, z + h))
        z += h
    return out


def eave_z(floors: int = len(FLOOR_H)) -> float:
    return sum(floor_heights(floors))


def top_z(floors: int = len(FLOOR_H)) -> float:
    return eave_z(floors) + PARAPET_H + COPING_H


def pier_u(k: int) -> tuple[float, float]:
    return (k * BAY_W - PIER_W / 2, k * BAY_W + PIER_W / 2)


def bay_opening_u(i: int) -> tuple[float, float]:
    return (i * BAY_W + PIER_W / 2, (i + 1) * BAY_W - PIER_W / 2)


def face_extent(bays: int) -> tuple[float, float]:
    return (-PIER_W / 2, bays * BAY_W + PIER_W / 2)


def room_depth(plan: FacePlan, bay: int, floor: int) -> float:
    if floor > 0 or plan.corner_end is None:
        return UPPER_ROOM_DEPTH
    near = abs(bay - plan.corner_end) < CORNER_NEAR_BAYS
    return UPPER_ROOM_DEPTH if near else DEEP_ROOM_DEPTH


def openings(kind: str, floor: int, bay: int) -> list[Opening]:
    u0, u1 = bay_opening_u(bay)
    f0 = floor_bounds(floor + 1)[floor][0]
    if floor == 0:
        if kind in ("shop", "shop_door"):
            return [Opening(u0, u1, PLINTH_H, SIGN_BAND[0], 3, (SHOP_TRANSOM_V,))]
        if kind == "entrance":
            return [Opening(u0, u1, 0.0, SIGN_BAND[0], 3, (2.35,))]
        return []
    if kind == "ribbon":
        return [Opening(u0, u1, f0 + 0.9, f0 + 2.7, 3, (f0 + 2.1,))]
    if kind == "pair":
        return [
            Opening(u0, u0 + 1.0, f0 + 0.7, f0 + 2.8, 1, (f0 + 2.15,)),
            Opening(u1 - 1.0, u1, f0 + 0.7, f0 + 2.8, 1, (f0 + 2.15,)),
        ]
    if kind == "single":
        c = (u0 + u1) / 2
        return [Opening(c - 0.7, c + 0.7, f0 + 0.6, f0 + 2.8, 2, (f0 + 2.15,))]
    if kind == "tall":
        return [Opening(u0, u1, f0 + 0.3, f0 + 2.9, 2, (f0 + 2.3,))]
    if kind == "sill_wall":
        return [Opening(u0, u1, f0 + 0.2, f0 + 2.7, 2, (f0 + 2.1,), parapet=0.95)]
    return []


def upper_row(
    cycle: tuple[tuple[str, ...], ...], floor: int, bays: int, solid_first: bool
) -> tuple[str, ...]:
    kinds = cycle[(floor - 1) % len(cycle)]
    return tuple("solid" if solid_first and b == 0 else kinds[b % len(kinds)] for b in range(bays))


def make_plan(
    name: str,
    bays: int,
    floors: int,
    ground: tuple[str, ...],
    cycle: tuple[tuple[str, ...], ...],
    corner_end: int | None,
    solid_first: bool = False,
    cornice: bool = True,
) -> FacePlan:
    upper = tuple(upper_row(cycle, f, bays, solid_first) for f in range(1, floors))
    return FacePlan(name, bays, ground, upper, corner_end, cornice)


MAIN_CYCLE = (("ribbon",), ("pair",), ("ribbon", "sill_wall"))


def south_plan() -> FacePlan:
    ground = ("shop", "shop_door", "shop", "entrance", "shop", "shop", "shop", "shop")
    return make_plan("south", 8, 4, ground, MAIN_CYCLE, 7)


def east_plan() -> FacePlan:
    ground = ("solid", "shop", "shop_door", "shop", "shop")
    return make_plan("east", 5, 4, ground, MAIN_CYCLE, 0, solid_first=True)


def blank_plan(name: str, bays: int, floors: int = 4, cornice: bool = True) -> FacePlan:
    upper = tuple(("blank",) * bays for _ in range(floors - 1))
    return FacePlan(name, bays, ("blank",) * bays, upper, None, cornice)
