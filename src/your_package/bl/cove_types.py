import math
from dataclasses import dataclass

from your_package.bl.footprint import Box

SIZES: dict[str, tuple[float, float, float]] = {
    "anchor": (1.7, 1.0, 1.88),
    "barrel": (1.04, 0.99, 0.9),
    "bridge_wood": (8.6, 2.54, 2.5),
    "campfire": (1.5, 1.5, 0.8),
    "cannon": (1.12, 2.2, 1.02),
    "cargo_pile": (2.57, 1.6, 1.9),
    "chest": (1.2, 0.87, 0.78),
    "cliff_block": (8.0, 6.5, 7.2),
    "cliff_block_b": (8.0, 6.5, 9.72),
    "cliff_block_c": (8.0, 6.5, 5.01),
    "cliff_stairs": (4.0, 5.0, 4.65),
    "crane": (4.6, 8.17, 8.7),
    "crate": (1.16, 1.16, 0.9),
    "dinghy": (2.21, 4.75, 1.0),
    "fern": (2.33, 2.37, 0.87),
    "fish_rack": (3.0, 0.92, 1.92),
    "flag_pole": (2.05, 0.6, 6.4),
    "fort_gate": (10.2, 6.2, 10.8),
    "fort_tower": (6.5, 6.4, 15.5),
    "fort_wall": (6.0, 1.86, 4.5),
    "galleon": (7.0, 27.15, 23.4),
    "grass_tuft": (0.66, 0.77, 0.91),
    "hut_a": (5.6, 5.4, 4.64),
    "hut_b": (4.8, 6.05, 5.37),
    "lantern_post": (1.33, 0.55, 3.1),
    "lighthouse": (8.11, 8.61, 18.0),
    "net_rack": (3.7, 0.5, 2.44),
    "palm_lean": (5.39, 5.17, 7.92),
    "palm_straight": (5.28, 5.18, 7.97),
    "pier_end": (5.0, 4.96, 3.3),
    "pier_stairs": (2.9, 4.0, 3.6),
    "pier_straight": (3.0, 6.0, 3.3),
    "raft": (2.61, 3.6, 3.6),
    "rock_large": (6.54, 5.27, 4.4),
    "rock_medium": (2.84, 2.61, 2.25),
    "rock_small": (1.12, 1.1, 0.9),
    "rope_coil": (1.19, 0.97, 0.5),
    "sea_arch": (12.0, 5.3, 8.4),
    "shrub": (2.21, 1.54, 1.35),
    "signpost": (1.65, 0.91, 2.4),
    "sloop": (3.96, 16.1, 13.5),
    "smithy": (7.2, 5.4, 6.3),
    "tavern": (11.0, 10.0, 9.6),
    "warehouse": (12.6, 7.6, 6.24),
    "watchtower": (5.2, 5.2, 12.0),
    "wreck_hull": (5.6, 9.0, 4.0),
}
FOOTPRINT_OFFSET: dict[str, tuple[float, float]] = {"galleon": (0.0, -1.9)}
DRAFT = {"galleon": 2.0, "sloop": 1.4, "dinghy": 0.3, "raft": 0.2}
BUILDINGS = frozenset({"tavern", "hut_a", "hut_b", "warehouse", "smithy", "fort_gate"})
TOWERS = frozenset({"watchtower", "fort_tower", "lighthouse"})
STRUCTURES = frozenset(
    {
        "pier_straight",
        "pier_end",
        "pier_stairs",
        "bridge_wood",
        "cliff_stairs",
        "crane",
        "fort_wall",
    }
)
SHIPS = frozenset({"galleon", "sloop", "dinghy", "raft", "wreck_hull"})
PLANTS = frozenset({"palm_lean", "palm_straight", "shrub", "fern", "grass_tuft"})
ROCKS = frozenset(
    {
        "cliff_block",
        "cliff_block_b",
        "cliff_block_c",
        "rock_large",
        "rock_medium",
        "rock_small",
        "sea_arch",
    }
)
SOLID = BUILDINGS | TOWERS | STRUCTURES | SHIPS
STANDING = BUILDINGS | TOWERS | {"crane"}


@dataclass(frozen=True)
class Item:
    name: str
    x: float
    y: float
    rot_deg: float = 0.0
    z: float | None = None
    dz: float = 0.0

    @property
    def box(self) -> Box:
        w, d, _ = SIZES[self.name]
        ox, oy = FOOTPRINT_OFFSET.get(self.name, (0.0, 0.0))
        c, s = math.cos(math.radians(self.rot_deg)), math.sin(math.radians(self.rot_deg))
        return Box(self.x + c * ox - s * oy, self.y + s * ox + c * oy, self.rot_deg, w, d)

    @property
    def front(self) -> tuple[float, float]:
        r = math.radians(self.rot_deg)
        return (math.sin(r), -math.cos(r))

    @property
    def right(self) -> tuple[float, float]:
        r = math.radians(self.rot_deg)
        return (math.cos(r), math.sin(r))


def face_rot(fx: float, fy: float) -> float:
    return math.degrees(math.atan2(fx, -fy))


def axis_rot(dx: float, dy: float) -> float:
    return math.degrees(math.atan2(dy, dx))
