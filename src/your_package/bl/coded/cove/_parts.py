from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import SIDE_DIR, openings


def laps(
    k: Kit,
    w: float,
    d: float,
    z0: float,
    h: float,
    color: str,
    n: int = 4,
    x: float = 0.0,
    y: float = 0.0,
) -> None:
    gap = h / (n + 1)
    for i in range(1, n + 1):
        k.box(x, y, z0 + gap * i - 0.06, w + 0.08, d + 0.08, 0.12, color)


def posts(
    k: Kit, w: float, d: float, z0: float, h: float, color: str, x: float = 0.0, y: float = 0.0
) -> None:
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(x + sx * (w / 2 + 0.02), y + sy * (d / 2 + 0.02), z0, 0.22, 0.22, h, color)


def plank_walls(
    k: Kit,
    w: float,
    d: float,
    z0: float,
    h: float,
    wall: str,
    trim: str,
    n: int = 4,
    x: float = 0.0,
    y: float = 0.0,
) -> None:
    k.box(x, y, z0, w, d, h, wall)
    laps(k, w, d, z0, h, trim, n, x, y)
    posts(k, w, d, z0, h, trim, x, y)


def windows(
    k: Kit,
    w: float,
    d: float,
    z: float,
    frame: str,
    pane: str,
    nf: int,
    ns: int,
    ww: float = 0.9,
    wh: float = 1.1,
    door_x: float | None = None,
    x: float = 0.0,
    y: float = 0.0,
) -> None:
    for side, along, plane, n in (
        ("front", w, y - d / 2, nf),
        ("back", w, y + d / 2, nf),
        ("left", d, x - w / 2, ns),
        ("right", d, x + w / 2, ns),
    ):
        centres = [-along / 2 + along * (i + 0.5) / n for i in range(n)]
        base = x if side in ("front", "back") else y
        if side == "front" and door_x is not None:
            centres = [c for c in centres if abs(base + c - door_x) > 1.4]
        openings(k, side, plane, [base + c for c in centres], z, ww, wh, frame, pane)


def door(
    k: Kit, plane: float, x: float, frame: str, pane: str, w: float = 1.3, h: float = 2.2
) -> None:
    openings(k, "front", plane, [x], 0.0, w, h, frame, pane)


def stilts(
    k: Kit, w: float, d: float, h: float, color: str, mid: bool = False, r: float = 0.15
) -> None:
    ys = (-d / 2 + 0.2, 0.0, d / 2 - 0.2) if mid else (-d / 2 + 0.2, d / 2 - 0.2)
    for sx in (-1, 1):
        for y in ys:
            k.cyl(sx * (w / 2 - 0.2), y, 0, r, h, color, seg=6)


__all__ = ["SIDE_DIR", "door", "laps", "plank_walls", "posts", "stilts", "windows"]
