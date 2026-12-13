import math
from dataclasses import dataclass

from your_package.bl.facade_block import FaceInstance
from your_package.bl.footprint import Box

# (w along local x, d along local y); the model front faces local -Y
FOOT: dict[str, tuple[float, float]] = {
    "tree": (0.9, 0.9),
    "lamp": (0.35, 0.35),
    "hydrant": (0.6, 0.4),
    "trash": (1.78, 0.56),
    "bench": (1.74, 0.77),
    "bollard": (0.2, 0.2),
    "utility_box": (0.7, 0.45),
    "postbox": (0.6, 0.5),
    "car_sedan": (1.8, 4.2),
    "car_van": (1.9, 4.8),
    "vending_machine": (0.85, 0.75),
    "a_frame_sign": (0.65, 0.5),
    "crate_stack": (0.55, 0.4),
    "trash_bags": (0.9, 0.7),
    "traffic_cone": (0.35, 0.35),
    "planter": (0.8, 0.4),
    "ac_unit": (0.8, 0.35),
    "wall_lamp": (0.2, 0.25),
    "roof_ac": (2.0, 0.9),
}
COLLIDE = frozenset(
    {"tree", "lamp", "bench", "car_sedan", "car_van", "vending_machine", "hydrant", "bollard"}
)


@dataclass(frozen=True)
class Item:
    kind: str
    x: float
    y: float
    yaw: float = 0.0
    z: float = 0.0
    scale: float = 1.0
    level: str = "ground"
    surface: str = "walk"

    @property
    def box(self) -> Box:
        w, d = FOOT[self.kind]
        if self.kind == "tree":
            return Box(self.x, self.y, 0.0, w, d)
        return Box(self.x, self.y, self.yaw, w * self.scale, d * self.scale)


@dataclass(frozen=True)
class Wall:
    building: str
    name: str
    ox: float
    oy: float
    rot_deg: float
    ground: tuple[str, ...]

    def point(self, u: float, n: float) -> tuple[float, float]:
        c, s = math.cos(math.radians(self.rot_deg)), math.sin(math.radians(self.rot_deg))
        return (self.ox + c * u + s * n, self.oy + s * u - c * n)

    def bay_center_u(self, bay: int) -> float:
        return bay * 3.0 + 1.5


def wall_of(building: str, face: FaceInstance) -> Wall:
    return Wall(
        building, face.plan.name, face.origin[0], face.origin[1], face.rot_deg, face.plan.ground
    )


def against_wall(
    kind: str,
    wall: Wall,
    u: float,
    gap: float,
    scale: float = 1.0,
    yaw_jitter: float = 0.0,
    surface: str = "walk",
) -> Item:
    depth = FOOT[kind][1] * scale
    x, y = wall.point(u, gap + depth / 2)
    return Item(kind, x, y, wall.rot_deg + yaw_jitter, scale=scale, surface=surface)
