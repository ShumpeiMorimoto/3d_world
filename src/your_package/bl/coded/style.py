from dataclasses import dataclass

Ref = tuple[str, str, float]


@dataclass(frozen=True)
class KindStyle:
    max_tris: int
    max_colors: int
    min_bevel: float
    side_checked: bool
    per_sheet: int
    refs: tuple[Ref, ...]


# Dict order = display order in tables and sheets. Adding a kind = one entry here.
# refs: (pack, name, height_m); fantasy-town-kit parts are scaled by unit instead.
STYLE: dict[str, KindStyle] = {
    "building": KindStyle(
        max_tris=1800,
        max_colors=8,
        min_bevel=0.02,
        side_checked=True,
        per_sheet=3,
        refs=(
            ("city-kit-suburban", "building-type-a", 4.5),
            ("city-kit-suburban", "building-type-h", 4.5),
        ),
    ),
    "tower": KindStyle(
        max_tris=2000,
        max_colors=8,
        min_bevel=0.02,
        side_checked=True,
        per_sheet=3,
        refs=(
            ("city-kit-commercial", "building-skyscraper-d", 0),
            ("city-kit-commercial", "building-skyscraper-b", 0),
        ),
    ),
    "structure": KindStyle(
        max_tris=900,
        max_colors=6,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=5,
        refs=(
            ("fantasy-town-kit", "wall", 0),
            ("fantasy-town-kit", "fence", 0),
            ("fantasy-town-kit", "stairs-stone", 0),
        ),
    ),
    "vehicle": KindStyle(
        max_tris=2600,
        max_colors=6,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=4,
        refs=(("car-kit", "sedan", 0), ("car-kit", "taxi", 0), ("car-kit", "delivery", 0)),
    ),
    "ship": KindStyle(
        max_tris=2300,
        max_colors=8,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=3,
        refs=(
            ("pirate-kit", "ship-pirate-large", 0),
            ("pirate-kit", "ship-pirate-small", 0),
            ("pirate-kit", "boat-row-large", 0),
        ),
    ),
    "prop": KindStyle(
        max_tris=450,
        max_colors=6,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=6,
        refs=(
            ("fantasy-town-kit", "stall-red", 0),
            ("fantasy-town-kit", "lantern", 0),
            ("survival-kit", "barrel", 0.9),
        ),
    ),
    "plant": KindStyle(
        max_tris=450,
        max_colors=5,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=5,
        refs=(("fantasy-town-kit", "tree", 0), ("fantasy-town-kit", "hedge", 0)),
    ),
    "tree": KindStyle(
        max_tris=900,
        max_colors=7,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=3,
        refs=(("nature-kit", "tree_thin_dark", 0), ("nature-kit", "tree_detailed", 0)),
    ),
    "rock": KindStyle(
        max_tris=560,
        max_colors=4,
        min_bevel=0.02,
        side_checked=False,
        per_sheet=5,
        refs=(
            ("pirate-kit", "rocks-sand-a", 0),
            ("pirate-kit", "rocks-b", 0),
            ("pirate-kit", "rocks-c", 0),
        ),
    ),
}


@dataclass(frozen=True)
class FineStyle:
    max_tris: int
    max_colors: int
    min_bevel: float
    seg_max: int
    min_nonaxis: float
    min_feat_edge: float
    min_tiny: float


# Upper bounds: rounded p90 of a commercial low-poly pack; lower bounds: its p10 where the metric
# separates that pack from this repo's standard-grade assets. No bound (0) where it does not
# (buildings: only feat_edge separates weakly; props: nonaxis does not). Measured in
# .scratch/synty_cmp/calibration.md. Kinds absent here cannot use grade "fine".
FINE: dict[str, FineStyle] = {
    "vehicle": FineStyle(13100, 16, 0.008, 24, 0.22, 4.6, 0.006),
    "prop": FineStyle(700, 9, 0.008, 24, 0.0, 4.8, 0.0006),
    "tree": FineStyle(2500, 6, 0.008, 24, 0.8, 5.8, 0.0),
    "building": FineStyle(1800, 16, 0.008, 24, 0.0, 0.0, 0.0),
    "structure": FineStyle(1100, 8, 0.008, 24, 0.0, 2.1, 0.0),
}


@dataclass(frozen=True)
class Limits:
    max_tris: int
    max_colors: int
    min_bevel: float
    seg_max: int


def limits(kind: str, grade: str) -> Limits:
    fine = FINE.get(kind)
    if grade == "fine" and fine:
        return Limits(fine.max_tris, fine.max_colors, fine.min_bevel, fine.seg_max)
    std = STYLE[kind]
    return Limits(std.max_tris, std.max_colors, std.min_bevel, SEG_MAX)


SEG_MIN = 6
SEG_MAX = 16
FEAT_MIN_DEG = 20.0
AXIS_TOL_DEG = 10.0
TINY_EDGE = 0.10
WELD = 1e-4
SIZE_TOL = 0.12
SIZE_TOL_ABS = 0.03
BASE_TOL = 0.01
SYM_TOL = 0.015
MIN_FACE_AREA = 1e-7

SIDE_MIN_SHARE = 0.2
SIDE_MIN_COLORS = 2
SIDE_COLOR_AREA = 0.08
SIDE_AXIS_COS = 0.9

BLANK_CELL = 0.1
BLANK_BAND = 2.5
BLANK_STEP = 0.5
BLANK_RANK = 3
BLANK_MAX_AREA = 17.5

SIDES = {"front": (0, -1), "back": (0, 1), "left": (-1, 0), "right": (1, 0)}
