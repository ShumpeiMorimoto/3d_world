from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import gable_roof


def snow_roof(
    k: Kit,
    across: float,
    along: float,
    z0: float,
    rise: float,
    roof: str,
    ridge: str = "y",
    over: float = 0.4,
    x: float = 0.0,
    y: float = 0.0,
    pad: float = 0.18,
    icicles: int = 4,
    gable: str = "dbrown",
) -> None:
    """Gable roof under a snow slab with eave lips, ridge roll and icicles (ridge 'x' or 'y')."""
    a = across / 2 + over
    gable_roof(k, x, y, z0, across, along, rise, roof, over=over, ridge=ridge, wall_color=gable)

    def zt(u: float) -> float:
        return z0 + rise * (1 - abs(u) / a)

    def at(u: float, v: float) -> tuple[float, float]:
        return (x - v, y + u) if ridge == "x" else (x + u, y + v)

    def dims(su: float, sv: float) -> tuple[float, float]:
        return (sv, su) if ridge == "x" else (su, sv)

    s = a - 0.35
    half = along / 2 + over - 0.3
    pts = [
        (-s, zt(s) - 0.04),
        (-s, zt(s) + pad),
        (0, z0 + rise + pad + 0.1),
        (s, zt(s) + pad),
        (s, zt(s) - 0.04),
        (0, z0 + rise - 0.04),
    ]
    k.extrude(pts, "xz", -half, half, "snow", rz=1.5708 if ridge == "x" else 0.0, at=(x, y))
    start = at(0, half if ridge == "x" else -half)
    k.cyl(start[0], start[1], z0 + rise + pad - 0.02, 0.26, 2 * half, "snow", seg=8, axis=ridge)
    for sgn in (-1, 1):
        px, py = at(sgn * (a - 0.2), 0)
        bw, bd = dims(0.38, 2 * half + 0.1)
        low = zt(a - 0.2) - 0.08
        k.box(px, py, low, bw, bd, 0.3, "snow")
        for i in range(icicles):
            v = -half + (i + 0.5) * 2 * half / icicles
            h = 0.28 + 0.14 * ((i * 5 + (sgn > 0)) % 3) / 2
            ix, iy = at(sgn * (a - 0.1), v)
            k.cyl(ix, iy, low - h + 0.04, 0.01, h, "ice", seg=6, r2=0.06)
