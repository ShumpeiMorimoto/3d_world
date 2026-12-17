from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.snow._roof import snow_roof

FOUND = 0.45


def logs(
    k: Kit, w: float, d: float, z0: float, h: float, x: float = 0.0, y: float = 0.0,
    pitch: float = 0.3, wall: str = "dbrown", seam: str = "log",
) -> None:  # fmt: skip
    k.box(x, y, z0, w, d, h, wall)
    n = max(1, int(h / pitch))
    for i in range(1, n + 1):
        k.box(x, y, z0 + i * h / (n + 1) - 0.03, w + 0.08, d + 0.08, 0.06, seam)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(x + sx * (w / 2 + 0.02), y + sy * (d / 2 + 0.02), z0, 0.2, 0.2, h, seam)


def dress(
    k: Kit, w: float, d: float, z: float, nf: int, ns: int, door_x: float | None = None,
    x: float = 0.0, y: float = 0.0, ww: float = 0.8, wh: float = 0.9,
) -> None:  # fmt: skip
    for side, along, plane, n in (
        ("front", w, y - d / 2, nf),
        ("back", w, y + d / 2, nf),
        ("left", d, x - w / 2, ns),
        ("right", d, x + w / 2, ns),
    ):
        base = x if side in ("front", "back") else y
        cs = [base - along / 2 + along * (i + 0.5) / n for i in range(n)]
        if side == "front" and door_x is not None:
            cs = [c for c in cs if abs(c - door_x) > 1.3]
        openings(k, side, plane, cs, z, ww, wh, "log", "yellow")


def door(k: Kit, x: float, plane: float, z: float = FOUND, w: float = 1.0, h: float = 1.9) -> None:
    openings(k, "front", plane, [x], z, w, h, "log", "red")
    k.box(x, plane - 0.2, 0, w + 0.5, 0.4, z - 0.15, "stone")


def chimney(k: Kit, x: float, y: float, z0: float, top: float, w: float = 0.7) -> None:
    k.box(x, y, z0, w, w, top - z0, "stone")
    k.box(x, y, top - 0.02, w + 0.16, w + 0.16, 0.16, "snow")


def firewood(k: Kit, x: float, y: float, w: float = 1.6, rz: float = 0.0) -> None:
    k.box(x, y, 0, w, 0.5, 0.95, "plank", rz=rz)
    for i in range(3):
        k.box(x, y, 0.2 + i * 0.28, w + 0.04, 0.54, 0.05, "log", rz=rz)
    k.box(x, y, 0.95, w + 0.1, 0.6, 0.16, "snow", rz=rz)


def drifts(k: Kit, w: float, d: float, x: float = 0.0, y: float = 0.0) -> None:
    k.box(x - w / 2 + 0.2, y - d / 2 - 0.3, 0, 1.3, 0.5, 0.3, "snow")
    k.box(x + w / 2 - 0.4, y + d / 2 + 0.3, 0, 1.6, 0.5, 0.26, "snow")


def cabin(
    k: Kit, w: float, d: float, wh: float, rise: float, roof: str, ridge: str = "y",
    nf: int = 2, ns: int = 1, x: float = 0.0, y: float = 0.0, door_x: float | None = None,
    chim: bool = True, over: float = 0.4,
) -> None:  # fmt: skip
    dx = x if door_x is None else door_x
    k.box(x, y, 0, w + 0.24, d + 0.24, FOUND, "stone")
    logs(k, w, d, FOUND, wh, x, y)
    dress(k, w, d, FOUND + 0.95, nf, ns, dx, x, y)
    door(k, dx, y - d / 2)
    across, along = (w, d) if ridge == "y" else (d, w)
    z_roof = FOUND + wh
    snow_roof(k, across, along, z_roof, rise, roof, ridge, over, x, y)
    if chim:
        cx, cy = (x, y + d / 2 - 0.8) if ridge == "y" else (x + w / 2 - 0.8, y)
        chimney(k, cx, cy, z_roof - 0.2, z_roof + rise + 0.7)
    drifts(k, w, d, x, y)
