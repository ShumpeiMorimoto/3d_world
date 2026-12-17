from dataclasses import dataclass

from .city_layout import Rect

TILE = 8.0
ROAD_HALF = 4.0
WALK = 4.0
X_HALF = 72.0
Y_HALF = 36.0
V_STREETS = (-36.0, 36.0)
ROAD_Z = 0.08
CURB = 0.15
WALK_Z = ROAD_Z + CURB
CELL = 2.0
PARK_PATH_X = (-2.0, 2.0)
PARK_PATH_Y = (20.0, 24.0)


@dataclass(frozen=True)
class RoadTile:
    kind: str
    x: float
    y: float
    rot_deg: float


@dataclass(frozen=True)
class Block:
    name: str
    rect: Rect
    park: bool


def road_rects() -> list[Rect]:
    rects = [Rect(-X_HALF, -ROAD_HALF, X_HALF, ROAD_HALF)]
    rects += [Rect(vx - ROAD_HALF, -Y_HALF, vx + ROAD_HALF, Y_HALF) for vx in V_STREETS]
    return rects


def blocks() -> list[Block]:
    out = []
    xs = {"w": (-X_HALF, -44.0), "m": (-28.0, 28.0), "e": (44.0, X_HALF)}
    ys = {"n": (ROAD_HALF + WALK, Y_HALF), "s": (-Y_HALF, -ROAD_HALF - WALK)}
    for ky, (y0, y1) in ys.items():
        for kx, (x0, x1) in xs.items():
            out.append(Block(kx + ky, Rect(x0, y0, x1, y1), park=(kx + ky == "mn")))
    return out


def road_tiles() -> list[RoadTile]:
    tiles: list[RoadTile] = []
    for m in range(-9, 9):
        x = 4.0 + TILE * m
        if abs(x) in V_STREETS:
            kind = "road-crossroad"
        elif abs(abs(x) - 36.0) == TILE:
            kind = "road-crossing"
        else:
            kind = "road-straight"
        tiles.append(RoadTile(kind, x, 0.0, 0.0))
    for vx in V_STREETS:
        for m in (-4, -3, -2, -1, 1, 2, 3, 4):
            y = TILE * m
            kind = "road-crossing" if abs(y) == TILE else "road-straight"
            tiles.append(RoadTile(kind, vx, y, 90.0))
    return tiles


def on_road(x: float, y: float, margin: float = 0.0) -> bool:
    return any(
        r.grow(margin).x0 <= x <= r.grow(margin).x1 and r.grow(margin).y0 <= y <= r.grow(margin).y1
        for r in road_rects()
    )


def in_block(x: float, y: float, margin: float = 0.0) -> Block | None:
    for b in blocks():
        r = b.rect.grow(margin)
        if r.x0 <= x <= r.x1 and r.y0 <= y <= r.y1:
            return b
    return None
