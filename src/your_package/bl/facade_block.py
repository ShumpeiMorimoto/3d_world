from dataclasses import dataclass

from your_package.bl.facade_grid import (
    MAIN_CYCLE,
    FacePlan,
    blank_plan,
    make_plan,
    top_z,
)
from your_package.bl.facade_layers import BAY_W, PIER_W
from your_package.bl.facade_style import BRICK_STYLE, MAIN_STYLE, MODERN_STYLE, Style
from your_package.bl.street_plan import SIDEWALK_W

Vec3 = tuple[float, float, float]
SEAM = 0.05


@dataclass(frozen=True)
class BuildingSpec:
    name: str
    x0: float
    bays: int
    side_bays: int
    floors: int
    style: Style
    ground: tuple[str, ...]
    cycle: tuple[tuple[str, ...], ...]
    cornice: bool
    east_ground: tuple[str, ...] | None = None
    west_windows: bool = False

    @property
    def width(self) -> float:
        return self.bays * BAY_W + PIER_W

    @property
    def depth(self) -> float:
        return self.side_bays * BAY_W + PIER_W

    @property
    def x1(self) -> float:
        return self.x0 + self.width

    @property
    def top(self) -> float:
        return top_z(self.floors)


@dataclass(frozen=True)
class FaceInstance:
    plan: FacePlan
    origin: Vec3
    rot_deg: float
    corner: bool


def faces(spec: BuildingSpec) -> list[FaceInstance]:
    ox = spec.x0 + PIER_W / 2
    far = spec.bays * BAY_W
    south = make_plan(
        "south", spec.bays, spec.floors, spec.ground, spec.cycle, None, cornice=spec.cornice
    )
    corner_east = spec.east_ground is not None
    if corner_east:
        south = make_plan(
            "south",
            spec.bays,
            spec.floors,
            spec.ground,
            spec.cycle,
            spec.bays - 1,
            False,
            spec.cornice,
        )
    out = [FaceInstance(south, (ox, 0.0, 0.0), 0.0, corner_east)]
    if spec.east_ground is not None:
        east = make_plan(
            "east", spec.side_bays, spec.floors, spec.east_ground, spec.cycle, 0, True, spec.cornice
        )
        out.append(FaceInstance(east, (ox + far + PIER_W / 2, PIER_W / 2, 0.0), 90.0, False))
    else:
        east = blank_plan("east", spec.side_bays, spec.floors, spec.cornice)
        out.append(FaceInstance(east, (ox + far + PIER_W / 2, PIER_W / 2, 0.0), 90.0, False))
    north = blank_plan("north", spec.bays, spec.floors, spec.cornice)
    out.append(FaceInstance(north, (ox + far, spec.depth, 0.0), 180.0, False))
    if spec.west_windows:
        west = make_plan(
            "west",
            spec.side_bays,
            spec.floors,
            ("solid",) * spec.side_bays,
            MAIN_CYCLE,
            None,
            solid_first=True,
            cornice=spec.cornice,
        )
    else:
        west = blank_plan("west", spec.side_bays, spec.floors, spec.cornice)
    out.append(FaceInstance(west, (spec.x0, spec.depth - PIER_W / 2, 0.0), 270.0, False))
    return out


MAIN = BuildingSpec(
    "main",
    -PIER_W / 2,
    8,
    5,
    4,
    MAIN_STYLE,
    ("shop", "shop_door", "shop", "entrance", "shop", "shop", "shop", "shop"),
    MAIN_CYCLE,
    True,
    east_ground=("solid", "shop", "shop_door", "shop", "shop"),
)
LEFT = BuildingSpec(
    "left",
    -PIER_W / 2 - SEAM - (6 * BAY_W + PIER_W),
    6,
    4,
    5,
    BRICK_STYLE,
    ("shop", "shop", "entrance", "shop", "shop_door", "shop"),
    (("single",), ("tall",), ("ribbon",), ("single", "pair")),
    True,
    west_windows=True,
)
RIGHT_X0 = MAIN.x1 + SIDEWALK_W + 0.2 + 8.0 + 0.2 + SIDEWALK_W
RIGHT = BuildingSpec(
    "right",
    RIGHT_X0,
    5,
    4,
    3,
    MODERN_STYLE,
    ("shop", "shop_door", "shop", "shop", "shop"),
    (("pair", "ribbon"), ("ribbon",)),
    False,
    west_windows=True,
)
BUILDINGS = (MAIN, LEFT, RIGHT)
