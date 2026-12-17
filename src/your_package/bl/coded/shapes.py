import random

from your_package.bl.coded.prim import Kit


def _slope(a: float, rise: float, curve: float, n: int) -> list[tuple[float, float]]:
    pts = []
    for i in range(2 * n + 1):
        x = -a + a * i / n
        t = abs(x) / a
        pts.append((x, rise * (1 - t) ** curve))
    return pts


def gable_roof(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    d: float,
    rise: float,
    color: str,
    over: float = 0.3,
    thick: float = 0.14,
    curve: float = 1.0,
    ridge: str = "y",
    ridge_color: str | None = None,
    wall_color: str | None = None,
) -> None:
    """Ridge along y (ridge='x' turns it 90 deg). w spans the slopes, d is the ridge length."""
    a = w / 2 + over
    n = 3 if curve > 1.01 else 1
    top = _slope(a, rise, curve, n)
    low = [(px, pz - thick) for px, pz in reversed(top)]
    poly = [(px, z0 + pz) for px, pz in top + low]
    rz = 1.5708 if ridge == "x" else 0.0
    k.extrude(poly, "xz", -d / 2 - over, d / 2 + over, color, rz=rz, at=(x, y))
    if wall_color:
        end = rise * (1 - w / 2 / a) ** curve
        inner = [(px, pz) for px, pz in top if abs(px) < w / 2]
        tri = [(px, z0 + pz - thick - 0.02) for px, pz in [(-w / 2, end), *inner, (w / 2, end)]]
        k.extrude(tri, "xz", -d / 2, d / 2, wall_color, rz=rz, at=(x, y))
    if ridge_color:
        length = d + 2 * over
        size = (0.24, length) if ridge == "y" else (length, 0.24)
        k.box(x, y, z0 + rise - 0.06, size[0], size[1], 0.2, ridge_color)


def hip_roof(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    d: float,
    rise: float,
    color: str,
    over: float = 0.3,
) -> None:
    big_w, big_d = w + 2 * over, d + 2 * over
    top = (max(big_w - big_d, 0.0), 0.0) if big_w >= big_d else (0.0, big_d - big_w)
    k.box(x, y, z0, big_w, big_d, rise, color, top=top)


def irimoya_roof(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    d: float,
    rise: float,
    color: str,
    over: float = 0.4,
) -> None:
    low = rise * 0.45
    big_w, big_d = w + 2 * over, d + 2 * over
    inset = low * 1.2
    k.box(x, y, z0, big_w, big_d, low, color, top=(big_w - 2 * inset, big_d - 2 * inset))
    gable_roof(
        k,
        x,
        y,
        z0 + low,
        big_d - 2 * inset,
        big_w - 2 * inset,
        rise - low,
        color,
        over=0.0,
        ridge="x",
    )


def lattice(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    h: float,
    color: str,
    bars: int = 8,
    bar: float = 0.035,
    depth: float = 0.05,
    along: str = "x",
    back: str | None = None,
) -> None:
    """Vertical bars with top and bottom rails; along='x' faces -Y, along='y' faces +X."""
    if back:
        _rail(k, x, y, z0, w, h, depth * 0.4, back, along)
    for i in range(bars):
        s = -w / 2 + bar / 2 + (w - bar) * i / (bars - 1)
        _bar(k, x, y, z0, s, bar, depth, h, color, along)
    for z in (z0, z0 + h - bar):
        _rail(k, x, y, z, w, bar, depth, color, along)


def _bar(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    s: float,
    bar: float,
    depth: float,
    h: float,
    color: str,
    along: str,
) -> None:
    if along == "x":
        k.box(x + s, y, z0, bar, depth, h, color)
    else:
        k.box(x, y + s, z0, depth, bar, h, color)


def _rail(
    k: Kit,
    x: float,
    y: float,
    z: float,
    w: float,
    bar: float,
    depth: float,
    color: str,
    along: str,
) -> None:
    if along == "x":
        k.box(x, y, z, w, depth, bar, color)
    else:
        k.box(x, y, z, depth, w, bar, color)


def shoji(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    h: float,
    frame: str,
    paper: str,
    cols: int = 3,
    rows: int = 3,
    along: str = "x",
) -> None:
    thin = 0.04
    if along == "x":
        k.box(x, y, z0, w, thin, h, paper)
    else:
        k.box(x, y, z0, thin, w, h, paper)
    for i in range(cols + 1):
        s = -w / 2 + 0.02 + (w - 0.04) * i / cols
        _bar(k, x, y, z0, s, 0.04, 0.07, h, frame, along)
    for j in range(rows + 1):
        z = z0 + (h - 0.04) * j / rows
        _rail(k, x, y, z, w, 0.04, 0.07, frame, along)


def stone_courses(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    d: float,
    h: float,
    colors: tuple[str, ...],
    rows: int,
    seed: int = 1,
) -> None:
    rng = random.Random(seed)
    row_h = h / rows
    below: list[tuple[float, float, str]] = []
    for r in range(rows):
        current: list[tuple[float, float, str]] = []
        inset = 0.07 * (rows - 1 - r) / max(rows - 1, 1) * 2
        x_cur = -w / 2
        i = 0
        while x_cur < w / 2 - 0.05:
            seg = min(rng.uniform(0.5, 0.9) * (w / 3 if w < 3 else 1.0), w / 2 - x_cur)
            if w / 2 - x_cur - seg < 0.25:
                seg = w / 2 - x_cur
            banned = {c for a, b, c in below if a < x_cur + seg and b > x_cur}
            if current:
                banned.add(current[-1][2])
            pool = [c for c in colors if c not in banned] or list(colors)
            color = pool[rng.randrange(len(pool))]
            k.box(
                x + x_cur + seg / 2,
                y,
                z0 + r * row_h,
                seg - 0.02,
                d - 2 * inset,
                row_h - 0.01,
                color,
            )
            current.append((x_cur, x_cur + seg, color))
            x_cur += seg
            i += 1
        below = current
