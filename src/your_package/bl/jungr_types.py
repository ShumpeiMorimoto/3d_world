import math
from dataclasses import dataclass

from your_package.bl.footprint import Box

SIZES: dict[str, tuple[float, float, float]] = {
    "altar": (2.9, 2.9, 1.75),
    "arch_corbel": (6.25, 1.89, 5.5),
    "banana_plant": (4.05, 4.15, 2.39),
    "barrel": (0.93, 0.88, 1),
    "bridge_rope": (10, 1.57, 1.8),
    "bridge_stone": (8.04, 3.1, 1.9),
    "campfire": (1.61, 1.5, 0.9),
    "canoe": (4.1, 1.31, 0.5),
    "cliff_moss_a": (8, 4.6, 7),
    "cliff_moss_b": (6.1, 5.6, 9),
    "colonnade_broken": (7, 2.31, 4.3),
    "colonnade_standing": (7, 1.9, 5.3),
    "column_fallen": (4.82, 1.17, 1.28),
    "crate": (1.02, 0.83, 0.8),
    "fern_big": (2.78, 3.04, 0.78),
    "flower_patch": (1.4, 1.45, 0.9),
    "gate_ruin": (10.4, 3.53, 8.5),
    "glyph_block": (1.84, 1.84, 1.7),
    "gold_pile": (1.17, 1.07, 0.52),
    "lantern": (0.4, 0.4, 0.69),
    "ledge_falls": (7.8, 4.9, 3.4),
    "lily_pad": (1.98, 1.85, 0.3),
    "log_fallen": (6.16, 1.01, 1.3),
    "lookout_wood": (3.8, 3.8, 6.2),
    "map_table": (1.5, 1, 0.97),
    "mask_pillar": (1.62, 1.62, 3.6),
    "pack_pile": (1.79, 1.1, 0.78),
    "palm_jungle": (5.6, 5.6, 7.08),
    "pyramid_base": (25.43, 30.61, 3.97),
    "pyramid_mid": (15.32, 19.6, 6.76),
    "pyramid_shrine": (8.07, 8.17, 6.75),
    "pyramid_terrace": (20.2, 24.6, 3.96),
    "reeds": (0.75, 1.11, 2.2),
    "rock_moss_l": (5.3, 4.1, 3.5),
    "rock_moss_m": (3.1, 2.05, 1.6),
    "rock_moss_s": (1.25, 1.04, 0.8),
    "rope_ladder": (0.95, 0.12, 3),
    "shrub_a": (2.45, 1.65, 1.5),
    "shrub_b": (2.35, 1.75, 1.2),
    "signpost": (0.9, 0.3, 2),
    "stairs_grand": (4.34, 4, 2.2),
    "stele": (1.6, 1.6, 5),
    "stone_bowl": (1.66, 1.66, 1),
    "temple_small": (10.1, 8.1, 6.5),
    "tent_camp": (3.9, 3.34, 2.45),
    "torch_stand": (0.4, 0.4, 1.98),
    "treasury_entrance": (10.7, 5.83, 7.5),
    "tree_buttress_a": (10.5, 9.1, 19.4),
    "tree_buttress_b": (12.3, 10, 17.2),
    "tree_emergent": (11, 7, 26),
    "tree_leaning": (11.7, 7.5, 15.8),
    "tree_mid": (5, 4.6, 8.8),
    "tree_spreading": (11.8, 11, 10.2),
    "urn_broken": (1.2, 0.88, 0.5),
    "urn_whole": (0.92, 0.87, 1.05),
    "vine_hang": (2.13, 0.8, 6),
    "vine_wall": (3.35, 0.4, 3.15),
    "wall_broken": (4.15, 2.5, 2.7),
    "wall_intact": (4.2, 1.3, 3.35),
    "watch_tower_ruin": (5.4, 5.4, 14.9),
}
PYRAMID = ("pyramid_base", "pyramid_terrace", "pyramid_mid", "pyramid_shrine")
PYRAMID_Z = (0.0, 3.0, 6.0, 12.0)
BUILDINGS = frozenset({*PYRAMID, "temple_small", "gate_ruin", "treasury_entrance"})
TOWERS = frozenset({"watch_tower_ruin"})
BRIDGES = frozenset({"bridge_stone", "bridge_rope"})
CLIFFS = frozenset({"cliff_moss_a", "cliff_moss_b"})
WALLS = frozenset({"wall_intact", "wall_broken", "colonnade_standing", "colonnade_broken"})
TREES = frozenset(
    {
        "tree_buttress_a",
        "tree_buttress_b",
        "tree_emergent",
        "tree_leaning",
        "tree_spreading",
        "tree_mid",
        "palm_jungle",
    }
)
CAMP_SOLIDS = frozenset({"tent_camp", "lookout_wood"})
STRUCTURES = (
    BRIDGES
    | WALLS
    | CAMP_SOLIDS
    | {"arch_corbel", "altar", "stairs_grand", "ledge_falls", "map_table", "canoe"}
)
SOLID = BUILDINGS | TOWERS | STRUCTURES | CLIFFS | {"mask_pillar", "stele", "stone_bowl"}
STANDING = BUILDINGS | TOWERS | CAMP_SOLIDS | {"arch_corbel", "altar", "stairs_grand"}
VINES = frozenset({"vine_hang", "vine_wall"})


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
        if self.name in PYRAMID:
            w, d = SIZES["pyramid_base"][:2]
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
