from your_package.bl.coded.fine._car_paint import Paint
from your_package.bl.coded.fine._car_shape import Shape, bz, lin, side_x, sill_z, y_range
from your_package.bl.coded.prim import Kit

Pt = tuple[float, float]
BUMP = 0.07


def _rrect(x0: float, x1: float, z0: float, z1: float, c: float) -> list[Pt]:
    return [
        (x0 + c, z0),
        (x1 - c, z0),
        (x1, z0 + c),
        (x1, z1 - c),
        (x1 - c, z1),
        (x0 + c, z1),
        (x0, z1 - c),
        (x0, z0 + c),
    ]


def _lamp(
    k: Kit, s: Shape, sx: int, ys: list[float], inner: float, drop: tuple[float, float], color: str
) -> None:
    rings = []
    for y in ys:
        zt = lin(s.hood, y)
        outer = side_x(s, y) + 0.008
        ring = _rrect(inner, outer, zt - drop[0], zt - drop[1], 0.03)
        rings.append([(sx * x, z) for x, z in ring])
    k.loft(rings, ys, color)


def lamps(k: Kit, s: Shape, rear_color: str = "red") -> None:
    lo, hi = y_range(s)
    r = s.hw / 0.9
    front = [lo - 0.005, lo + 0.03, lo + 0.1, lo + 0.2, lo + 0.3]
    rear = [hi - 0.35, hi - 0.25, hi - 0.15, hi - 0.07, hi - 0.02, hi + 0.005]
    zt = lin(s.hood, lo)
    for sx in (-1, 1):
        _lamp(k, s, sx, front, 0.38 * r, (0.20, 0.09), "pearl")
        px = sx * (0.5 * s.hw + 0.18 * r)
        k.lathe(
            [(0, 0), (0.06, 0), (0.07, 0.02), (0.05, 0.045), (0, 0.05)],
            "silver",
            seg=10,
            axis="y",
            at=(px, lo - 0.008, zt - 0.16),
            rz=0.0,
        )
        k.box(
            sx * (0.5 * s.hw), lo - 0.002, zt - 0.075, 0.26 * r, 0.02, 0.022, "orange", bevel=0.008
        )
        if s.y_max is None:
            _lamp(k, s, sx, rear, 0.34 * r, (0.22, 0.08), rear_color)
            k.box(
                sx * 0.62 * r,
                hi + 0.0,
                lin(s.hood, hi) - 0.3,
                0.1,
                0.02,
                0.03,
                "orange",
                bevel=0.008,
            )


def bumpers(k: Kit, s: Shape, p: Paint) -> None:
    lo, hi = y_range(s)
    z0 = bz(s)
    ends = [(lo, -1)] + ([(hi, 1)] if s.y_max is None else [])
    for end, d in ends:
        ys = sorted(end + d * v for v in (BUMP, 0.04, -0.06, -0.18, -0.34))
        rings = []
        for y in ys:
            w = (
                side_x(
                    s, end + d * (abs(y - end) * 0.55 if (y - end) * d > 0 else -abs(y - end) * 0.6)
                )
                - 0.01
            )
            rings.append(_rrect(-w, w, z0, z0 + s.bumper_h, 0.06))
        k.loft(rings, ys, p.mid)
        wd = side_x(s, end) * 1.5
        k.box(0, end + d * (BUMP - 0.02), z0 - 0.01, wd, 0.04, 0.07, "graphite", bevel=0.012)


def grille(k: Kit, s: Shape) -> None:
    lo, hi = y_range(s)
    r = s.hw / 0.9
    ztop = lin(s.hood, lo + 0.02) - 0.07
    zb = bz(s) + s.bumper_h
    h = max(0.06, min(0.15, ztop - zb))
    k.box(0, lo - 0.002, zb, 0.56 * r, 0.04, h, "graphite", bevel=0.012)
    n = max(2, int(h / 0.036))
    for i in range(n):
        k.box(0, lo - 0.026, zb + 0.012 + 0.034 * i, 0.5 * r, 0.012, 0.014, "silver")
    k.box(0, lo - BUMP - 0.008, bz(s) + 0.06, 0.8 * r, 0.025, 0.1, "graphite", bevel=0.01)
    if s.y_max is None:
        k.box(0, hi + BUMP + 0.01, bz(s) + 0.08, 0.7 * r, 0.02, 0.05, "graphite", bevel=0.008)


def mirrors(k: Kit, s: Shape, p: Paint) -> None:
    my = s.cabin_ys[0] + 0.12
    cw = s.cabin_w
    ring = [
        (0.0, 0.0),
        (0.05, 0.015),
        (0.075, 0.05),
        (0.05, 0.09),
        (0.0, 0.105),
        (-0.05, 0.09),
        (-0.075, 0.05),
        (-0.05, 0.015),
    ]
    z0 = s.belt + 0.05
    g = s.mirror_reach
    for sx in (-1, 1):
        stations = [sx * (cw + f * g) for f in (0.14, 0.5, 0.9, 1.0)]
        scale = [0.7, 1.0, 1.0, 0.75]
        rings = [[(my + y * sc, z0 + z * sc) for y, z in ring] for sc in scale]
        k.loft(rings, stations, p.mid, axis="x")
        k.box(sx * (cw + 0.3 * g), my + 0.05, z0 - 0.02, 0.1, 0.04, 0.03, "graphite", bevel=0.008)
        k.box(sx * (cw + 0.86 * g), my + 0.075, z0 + 0.02, 0.07, 0.012, 0.05, "silver")


def doors(k: Kit, s: Shape) -> None:
    ds = s.door_ys
    for sx in (-1, 1):
        for y in ds:
            x = sx * (side_x(s, y) + 0.005)
            z0 = sill_z(s, y) + 0.07
            k.box(x, y, z0, 0.012, 0.012, max(0.2, lin(s.hood, y) - 0.12 - z0), "graphite")
        for y in s.handle_ys:
            x = sx * (side_x(s, y) + 0.005)
            k.box(x, y, lin(s.hood, y) - 0.22, 0.016, 0.15, 0.03, "silver")
        yc = (ds[0] + ds[-1]) / 2
        x = sx * (side_x(s, yc) + 0.005)
        k.box(x, yc, s.sill + 0.07, 0.012, ds[-1] - ds[0] + 0.0, 0.012, "graphite")


def plates(k: Kit, s: Shape) -> None:
    lo, hi = y_range(s)
    z0 = bz(s) + 0.08
    k.box(0, lo - BUMP - 0.012, z0, 0.52, 0.012, 0.11, "pearl")
    if s.y_max is None:
        k.box(0, hi + BUMP + 0.012, z0 + 0.1, 0.52, 0.012, 0.11, "pearl")


def underbody(k: Kit, s: Shape) -> None:
    lo, hi = y_range(s)
    r = s.hw / 0.9
    k.box(0, (lo + hi) / 2, 0.12, 1.3 * r, hi - lo - 0.35, 0.07, "graphite", bevel=0.02)
    if s.y_max is not None:
        return
    for sx in (-1, 1):
        k.tube(
            [
                (sx * 0.5 * r, 0.2, 0.16),
                (sx * 0.5 * r, hi - 0.8, 0.16),
                (sx * 0.5 * r, hi - 0.05, 0.2),
            ],
            0.035,
            "steel",
            seg=8,
        )
        k.tube(
            [(sx * 0.5 * r, hi - 0.05, 0.2), (sx * 0.5 * r, hi + 0.01, 0.2)], 0.045, "silver", seg=8
        )
