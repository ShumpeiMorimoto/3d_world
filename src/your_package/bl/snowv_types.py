import math
from dataclasses import dataclass

from your_package.bl.footprint import Box

SIZES: dict[str, tuple[float, float, float]] = {
    "axe_stump": (1.02, 0.92, 0.74),
    "bare_tree": (4.16, 4.02, 5.48),
    "barn": (9.8, 8.8, 7.45),
    "barrel": (0.92, 0.87, 1.0),
    "bell_tower": (5.2, 5.2, 11.9),
    "bench": (1.7, 0.52, 1.01),
    "bridge_plank": (10.6, 2.6, 2.6),
    "bridge_stone": (9.0, 2.74, 2.25),
    "cabin_l": (10.55, 7.35, 5.39),
    "cabin_small": (5.85, 4.9, 4.99),
    "cabin_two": (7.2, 6.69, 7.59),
    "chapel": (7.4, 12.69, 16.0),
    "cliff_block": (8.0, 6.5, 7.2),
    "cliff_block_b": (8.0, 6.5, 8.28),
    "crate": (1.4, 1.0, 1.6),
    "fence": (3.22, 0.3, 1.36),
    "flag_pole": (2.0, 0.9, 3.72),
    "gondola": (2.1, 1.7, 3.6),
    "ice_block": (2.2, 1.7, 2.3),
    "inn": (11.6, 9.85, 9.19),
    "lantern_post": (1.05, 0.75, 3.01),
    "mailbox": (0.52, 0.5, 1.46),
    "peak_a": (60.68, 51.9, 40.0),
    "peak_b": (92.79, 54.51, 46.0),
    "pine_large": (4.43, 4.43, 9.54),
    "pine_medium": (3.33, 3.33, 6.24),
    "pine_small": (2.03, 2.03, 3.44),
    "rock_large": (7.1, 4.7, 4.4),
    "rock_medium": (3.6, 2.6, 2.1),
    "rock_small": (1.3, 1.1, 0.85),
    "ropeway_pylon": (2.6, 3.0, 11.11),
    "sign_gate": (6.4, 1.6, 4.96),
    "ski_rack": (1.5, 0.81, 1.95),
    "sled_cargo": (1.2, 2.9, 1.15),
    "sleigh_horse": (1.3, 2.9, 1.35),
    "snow_pile": (1.9, 1.4, 1.3),
    "snow_shrub": (2.13, 1.5, 1.02),
    "snowman": (1.9, 1.1, 1.93),
    "stairs_slope": (2.22, 3.2, 2.71),
    "station_valley": (11.6, 11.9, 7.6),
    "stone_wall": (4.45, 0.9, 1.5),
    "waypost": (1.99, 0.9, 2.45),
    "well": (3.0, 2.65, 3.7),
    "woodpile": (1.6, 1.34, 0.9),
    "woodshed": (5.2, 3.8, 3.5),
    "workshop": (6.1, 6.63, 5.79),
}
HOUSES = frozenset({"cabin_small", "cabin_two", "cabin_l", "inn", "barn", "workshop"})
BUILDINGS = HOUSES | {"station_valley"}
TOWERS = frozenset({"chapel", "bell_tower"})
BRIDGES = frozenset({"bridge_plank", "bridge_stone"})
STRUCTURES = BRIDGES | {"woodshed", "well", "ropeway_pylon", "sign_gate", "stairs_slope"}
CLIFFS = frozenset({"cliff_block", "cliff_block_b"})
PEAKS = frozenset({"peak_a", "peak_b"})
LINEAR = frozenset({"fence", "stone_wall"})
TREES = frozenset({"pine_large", "pine_medium", "pine_small", "bare_tree"})
SOLID = BUILDINGS | TOWERS | STRUCTURES | CLIFFS
STANDING = BUILDINGS | TOWERS | {"woodshed", "well", "ropeway_pylon"}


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
        return Box(self.x, self.y, self.rot_deg, w, d)

    @property
    def front(self) -> tuple[float, float]:
        r = math.radians(self.rot_deg)
        return (math.sin(r), -math.cos(r))

    @property
    def right(self) -> tuple[float, float]:
        r = math.radians(self.rot_deg)
        return (math.cos(r), math.sin(r))

    def at(self, fwd: float, lat: float) -> tuple[float, float]:
        fx, fy = self.front
        rx, ry = self.right
        return (self.x + fx * fwd + rx * lat, self.y + fy * fwd + ry * lat)


def face_rot(fx: float, fy: float) -> float:
    return math.degrees(math.atan2(fx, -fy))


def axis_rot(dx: float, dy: float) -> float:
    return math.degrees(math.atan2(dy, dx))
