import random

from city_block.geom import (
    FRONT,
    R_END,
    ROAD_HALF,
    SW_END,
    SW_MID,
    Z_CURB,
    Z_DECAL,
    Z_ROAD,
    Z_SIDEWALK,
    Placement,
    rotate,
    turn,
)

ROAD = "/Game/Road/Kit_City_Road/SM_ROAD_19_"
SW = "/Game/Road/Kit_Sidewalk_A/Mesh/SM_Sidewalk_"
CURBS = (
    "/Game/Megascans/3D_Assets/Modular_Curb_5_M_00/Modular_Curb_5_M_LOD0_vcflbc0dw",
    "/Game/Megascans/3D_Assets/Modular_Curb_5_M_01/Modular_Curb_5_M_LOD0_vcjmecpdw",
    "/Game/Megascans/3D_Assets/Modular_Curb_5_M_02/Modular_Curb_5_M_LOD0_vccgfazdw",
)
DECAL = "/Game/Road/Kit_MeshDecals_A/Mesh/SM_"
TILES = (
    (600.0, "6_3", "ABCDE"),
    (300.0, "3_3", "ACDE"),
    (150.0, "1-5_3", "ACDE"),
    (75.0, "0-75_3", "AC"),
)


def road_arm(phi: float) -> list[Placement]:
    yaw = phi - 90.0
    out = [Placement("road", (ROAD + "5_0_19_meshed_inter",), 0, 0, Z_ROAD, yaw, label="Inter")]
    out.append(
        Placement(
            "road", (ROAD + "3_0_19_crosswalk",), *_pt(650, phi), Z_ROAD, yaw, label="Crosswalk"
        )
    )
    out.append(
        Placement(
            "road", (ROAD + "5_0_19_buffer",), *_pt(950, phi), Z_ROAD - 1, yaw, label="Buffer"
        )
    )
    s = 1450.0
    while s < R_END - 1:
        out.append(
            Placement("road", (ROAD + "20_0_0_road",), *_pt(s, phi), Z_ROAD - 1, yaw, label="Road")
        )
        s += 2000.0
    return out


def _pt(s: float, phi: float) -> tuple[float, float]:
    return rotate(s, 0.0, phi)


def tile_rect(
    rng: random.Random, x0: float, y0: float, x1: float, y1: float, label: str
) -> list[Placement]:
    out: list[Placement] = []
    along_x = (x1 - x0) >= (y1 - y0)
    pos = x0 if along_x else y0
    end = x1 if along_x else y1
    while end - pos > 70:
        length, code, letters = next(t for t in TILES if t[0] <= end - pos + 1)
        name = f"{SW}{code}_{rng.choice(letters)}"
        if along_x:
            out.append(
                Placement(
                    "sidewalk", (name,), pos, y0, Z_SIDEWALK, 0, (pos, y0, pos + length, y1), label
                )
            )
        else:
            out.append(
                Placement(
                    "sidewalk", (name,), x1, pos, Z_SIDEWALK, 90, (x0, pos, x1, pos + length), label
                )
            )
        pos += length
    return out


def sidewalk_quadrant(rng: random.Random) -> list[Placement]:
    a, b, c = ROAD_HALF, SW_MID, FRONT
    out = tile_rect(rng, a, a, b, b, "SwCorner")
    out += tile_rect(rng, b, a, SW_END, b, "SwX1")
    out += tile_rect(rng, b, b, SW_END, c, "SwX2")
    out += tile_rect(rng, a, b, b, SW_END, "SwY1")
    out += tile_rect(rng, b, c, c, SW_END, "SwY2")
    return out


def curb_arm(rng: random.Random, phi: float) -> list[Placement]:
    out: list[Placement] = []
    u = SW_MID
    while u < R_END - 1:
        out.append(
            turn(Placement("curb", (rng.choice(CURBS),), u + 500, ROAD_HALF, Z_CURB, 180), phi)
        )
        out.append(turn(Placement("curb", (rng.choice(CURBS),), u, -ROAD_HALF, Z_CURB, 0), phi))
        u += 500.0
    return out


def decals_arm(rng: random.Random, phi: float) -> list[Placement]:
    out: list[Placement] = []
    u = 1800.0 + rng.uniform(0, 300)
    while u < R_END - 800:
        out.append(
            turn(
                Placement("decal", (DECAL + "Painted_Parking_Line_01_inst",), u, 400, Z_DECAL, 0),
                phi,
            )
        )
        out.append(
            turn(
                Placement(
                    "decal", (DECAL + "Painted_Parking_Line_01_inst",), u + 125, -400, Z_DECAL, 180
                ),
                phi,
            )
        )
        u += 700.0
    for u in (3300.0, 6100.0, 9200.0):
        v = rng.uniform(-120, 120)
        out.append(
            turn(
                Placement(
                    "decal",
                    (DECAL + "Round_Manhole_Cover_01_inst",),
                    u,
                    v,
                    Z_DECAL + 2,
                    rng.uniform(0, 360),
                ),
                phi,
            )
        )
    return out
