import random

from your_package.bl.coded.jungle._moss_mass import drape_mass, mound
from your_package.bl.coded.jungle._stone import DARK, FACE, mask
from your_package.bl.coded.prim import Kit

LIT, MIDT, SHADE = "ruin_sand", "ruin_warm", "rock_dk"
TONES = (LIT, LIT, MIDT, MIDT, SHADE, SHADE)
H, CAP, OVER = 3.0, 0.35, 0.3
SETBACK, STEPS, STAIR_W, CHEEK = 2.5, 6, 4.4, 0.7
ROWS = ((0.0, 1.1), (1.95, 0.7))
BAND = (1.1, 0.85)
Span = tuple[float, float]


def slab(
    k: Kit, f: str, half: float, u: float, z0: float, ln: float, h: float, proud: float, c: str
) -> None:  # fmt: skip
    sx, sy = FACE[f]
    t, r = 0.2 + proud, half + (proud - 0.2) / 2
    if sx:
        k.box(sx * r, u, z0, t, ln, h, c)
    else:
        k.box(u, sy * r, z0, ln, t, h, c)


def course(
    k: Kit, f: str, half: float, z0: float, h: float, rnd: random.Random, spans: list[Span],
    lo: float, hi: float,
) -> None:  # fmt: skip
    for a, b in spans:
        u = a
        while b - u > 0.6:
            ln = min(rnd.uniform(lo, hi), b - u)
            ln = b - u if b - u - ln < 1.0 else ln
            roll = rnd.random()
            if roll >= 0.07:
                proud = 0.26 if roll < 0.15 else 0.07
                hh = h * 0.55 if roll > 0.94 else h
                c = rnd.choice(TONES)
                slab(k, f, half, u + ln / 2, z0 + 0.07, ln - 0.14, hh - 0.14, proud, c)
            u += ln


def motifs(
    k: Kit, f: str, half: float, rnd: random.Random, spans: list[Span], cell: float, rich: bool
) -> None:  # fmt: skip
    z0, h = BAND
    for a, b in spans:
        slab(k, f, half, (a + b) / 2, z0, b - a, BAND[1], 0.04, SHADE)
        n = int((b - a) / cell) if cell else 0
        if n < 1:
            continue
        for i in range(n):
            u = a + (b - a) * (i + 0.5) / n
            tall = i % 2 == 0
            hh = 0.55 if tall else 0.38
            slab(k, f, half, u, z0 + 0.15, 1.0, hh, 0.18, "ochre")
            if rich:
                slab(k, f, half, u, z0 + 0.15 + hh / 2 - 0.12, 0.45, 0.24, 0.3, "clay")


def quoins(k: Kit, half: float, z0: float) -> None:
    rows = list(ROWS) + [BAND]
    for r, (rz, rh) in enumerate(sorted(rows)):
        long_, short = 1.5, 1.0
        lx, ly = (long_, short) if r % 2 == 0 else (short, long_)
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = LIT if (r + (sx + sy) // 2) % 2 == 0 else MIDT
                k.box(
                    sx * (half + 0.12 - lx / 2), sy * (half + 0.12 - ly / 2), z0 + rz + 0.04,
                    lx, ly, rh - 0.08, c,
                )  # fmt: skip


def stair(k: Kit, half: float, z0: float, sign: int, width: float, walls: bool) -> None:
    run = SETBACK / STEPS
    edge = half + OVER
    pts = [(edge + SETBACK, 0.0)]
    for i in range(STEPS):
        top = 0.5 * (i + 1) - (0.03 if i == STEPS - 1 else 0.0)
        x = edge + SETBACK - run * i
        pts += [(x, top), (x - run, top)]
    pts += [(half, pts[-1][1]), (half, 0.0)]
    pts = [(sign * y, z) for y, z in pts]
    if sign > 0:
        pts.reverse()
    k.extrude(pts, "yz", -width / 2, width / 2, LIT, at=(0.0, 0.0))
    if not walls:
        return
    far = sign * (edge + SETBACK)
    for s in (-1, 1):
        cheek = [(far, 0.0), (sign * half, 0.0), (sign * half, 0.6 + 1.2 * (SETBACK + OVER)),
                 (far, 0.6)]  # fmt: skip
        if sign > 0:
            cheek.reverse()
        x = s * (width / 2 + CHEEK / 2)
        k.extrude(cheek, "yz", x - CHEEK / 2, x + CHEEK / 2, SHADE)


def drapes(
    k: Kit, half: float, z_top: float, rnd: random.Random, seed: int,
    spans: dict[str, list[Span]], n: int,
) -> None:  # fmt: skip
    for f in "fbls":
        for i in range(n if spans[f] else 0):
            a, b = rnd.choice(spans[f])
            if b - a < 1.0:
                continue
            u = rnd.uniform(a + 0.5, b - 0.5)
            w, drop = rnd.uniform(1.8, 3.2), rnd.uniform(1.2, 2.2)
            drape_mass(k, f, half, u, z_top, w, drop, seed + 11 * i + 3 * len(f))


def tier(
    k: Kit, w: float, z0: float, seed: int, lo: float = 2.6, hi: float = 4.0,
    cell: float = 3.4, back_cell: float = 0.0, caps: int = 2, drip: int = 2,
) -> None:  # fmt: skip
    half = w / 2
    rnd = random.Random(seed)
    k.box(0, 0, z0, w, w, H - CAP + 0.02, DARK)
    k.box(0, 0, z0 + H - CAP, w + 2 * OVER, w + 2 * OVER, CAP, MIDT)
    quoins(k, half, z0)
    edge = half - 1.7
    gap = STAIR_W / 2 + CHEEK + 0.05
    spans = {
        "f": [(-edge, -gap), (gap, edge)],
        "b": [(-edge, -1.3), (1.3, edge)],
        "l": [(-edge, edge)],
        "s": [(-edge, edge)],
    }
    spans = {f: [(a, b) for a, b in v if b - a > 0.8] for f, v in spans.items()}
    for f in "fbls":
        for rz, rh in ROWS:
            course(k, f, half, z0 + rz, rh, rnd, spans[f], lo, hi)
        motifs(k, f, half, rnd, spans[f], cell if f != "b" else back_cell, f != "b")
    stair(k, half, z0, -1, STAIR_W, True)
    stair(k, half, z0, 1, 2.4, False)
    drapes(k, half, z0 + H - CAP, rnd, seed, spans, drip)
    corners = [(-1, -1), (1, 1), (-1, 1), (1, -1)][:caps]
    for i, (sx, sy) in enumerate(corners):
        at = (sx * (half - 1.0), sy * (half - 1.0), z0 + H)
        mound(
            k,
            at,
            rnd.uniform(2.6, 3.6),
            rnd.uniform(2.0, 2.8),
            rnd.uniform(0.7, 1.0),
            seed + 31 * i,
        )


def pillars(k: Kit, y: float, x: float = 2.55) -> None:
    for s in (-1, 1):
        k.box(s * x, y, 0, 1.5, 1.5, 2.8, MIDT)
        k.box(s * x, y, 2.8, 1.7, 1.7, 0.35, LIT)
        mask(k, "f", y - 0.75, s * x, 0.9, 1.2)
