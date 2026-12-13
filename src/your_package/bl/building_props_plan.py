import random
from dataclasses import dataclass

from your_package.bl.facade_grid import eave_z
from your_package.bl.prop_item import Item, Wall, against_wall

LAMP_Z = 2.55


@dataclass(frozen=True)
class Downspout:
    building: str
    face: str
    u: float
    v0: float
    v1: float


@dataclass(frozen=True)
class Blade:
    building: str
    face: str
    u: float
    v0: float
    v1: float
    text: str
    palette: int


@dataclass(frozen=True)
class Awning:
    building: str
    face: str
    bay: int
    color: int
    tilt_deg: float
    skew: float


@dataclass(frozen=True)
class Roles:
    lamps: tuple[int, ...] = ()
    spouts: tuple[int, ...] = ()
    blades: tuple[tuple[int, str, int], ...] = ()
    awnings: tuple[tuple[int, int], ...] = ()
    vending: tuple[int, ...] = ()
    aframes: tuple[int, ...] = ()
    crates: tuple[int, ...] = ()
    planters: tuple[float, ...] = ()
    acs: tuple[float, ...] = ()
    trash: tuple[float, ...] = ()
    roof_acs: tuple[float, ...] = ()


ROLES: dict[tuple[str, str], Roles] = {
    ("main", "south"): Roles(
        lamps=(3, 4, 6),
        spouts=(0, 5),
        blades=((6, "喫茶店", 3),),
        awnings=((0, 0), (4, 2)),
        vending=(7,),
        aframes=(2, 5),
        crates=(2,),
        planters=(8.75, 12.3),
        roof_acs=(4.0, 8.2, 15.5),
    ),
    ("main", "east"): Roles(
        lamps=(3,),
        spouts=(4,),
        blades=((2, "薬局", 1),),
        awnings=((3, 3),),
        vending=(0,),
        aframes=(4,),
    ),
    ("main", "north"): Roles(
        acs=(5.0, 7.3, 11.0, 12.1, 16.8), trash=(1.7,), crates=(), roof_acs=()
    ),
    ("left", "south"): Roles(
        lamps=(2, 3, 5),
        spouts=(1, 5),
        blades=((4, "居酒屋", 1),),
        awnings=((1, 1),),
        aframes=(0, 5),
        crates=(3,),
        roof_acs=(5.0, 13.0),
    ),
    ("left", "west"): Roles(acs=(2.0, 3.2, 6.5), trash=(9.0,), spouts=()),
    ("right", "south"): Roles(
        lamps=(1, 3),
        spouts=(0,),
        awnings=((2, 4),),
        aframes=(3,),
        vending=(4,),
        roof_acs=(4.5, 10.0),
    ),
}


def _pier_u(k: int) -> float:
    return k * 3.0


def _wall_items(wall: Wall, roles: Roles, rng: random.Random, floors: int) -> list[Item]:
    out: list[Item] = []
    for k in roles.lamps:
        x, y = wall.point(_pier_u(k), 0.0)
        out.append(Item("wall_lamp", x, y, wall.rot_deg, z=LAMP_Z, level="wall", surface="wall"))
    for bay in roles.vending:
        u = wall.bay_center_u(bay) + rng.uniform(-0.3, 0.3)
        out.append(against_wall("vending_machine", wall, u, 0.08, yaw_jitter=rng.uniform(-2, 2)))
    for bay in roles.aframes:
        u = wall.bay_center_u(bay) + rng.uniform(-0.7, 0.7)
        out.append(
            against_wall(
                "a_frame_sign",
                wall,
                u,
                0.25 + rng.uniform(0, 0.15),
                yaw_jitter=rng.uniform(-14, 14),
            )
        )
    for bay in roles.crates:
        out.append(against_wall("crate_stack", wall, wall.bay_center_u(bay) + 1.0, 0.08))
    for u in roles.planters:
        out.append(
            against_wall(
                "planter", wall, u, 0.35 + rng.uniform(0, 0.1), yaw_jitter=rng.uniform(-4, 4)
            )
        )
    for u in roles.acs:
        out.append(
            against_wall(
                "ac_unit", wall, u + rng.uniform(-0.1, 0.1), 0.1, yaw_jitter=rng.uniform(-3, 3)
            )
        )
    for u in roles.trash:
        out.append(against_wall("trash_bags", wall, u, 0.15, yaw_jitter=rng.uniform(-10, 10)))
        out.append(against_wall("crate_stack", wall, u + 1.2, 0.1, yaw_jitter=rng.uniform(-5, 5)))
    top = eave_z(floors)
    for u in roles.roof_acs:
        x, y = wall.point(u, -1.2)
        out.append(Item("roof_ac", x, y, wall.rot_deg + 180.0, z=top, level="roof", surface="roof"))
    return out


def plan_building_items(walls: list[Wall], floors: dict[str, int], seed: int) -> list[Item]:
    rng = random.Random(seed)
    out: list[Item] = []
    for w in walls:
        roles = ROLES.get((w.building, w.name))
        if roles is not None:
            out += _wall_items(w, roles, rng, floors[w.building])
    return out


def plan_attachments(
    walls: list[Wall], floors: dict[str, int], seed: int
) -> tuple[list[Downspout], list[Blade], list[Awning]]:
    rng = random.Random(seed + 1)
    spouts: list[Downspout] = []
    blades: list[Blade] = []
    awnings: list[Awning] = []
    for w in walls:
        roles = ROLES.get((w.building, w.name))
        if roles is None:
            continue
        top = eave_z(floors[w.building])
        for k in roles.spouts:
            spouts.append(Downspout(w.building, w.name, _pier_u(k), 0.0, top - 0.45))
        for k, text, palette in roles.blades:
            blades.append(Blade(w.building, w.name, _pier_u(k), 2.7, 4.35, text, palette))
        for bay, color in roles.awnings:
            awnings.append(
                Awning(
                    w.building, w.name, bay, color, rng.uniform(17, 26), rng.uniform(-0.12, 0.12)
                )
            )
    return spouts, blades, awnings
