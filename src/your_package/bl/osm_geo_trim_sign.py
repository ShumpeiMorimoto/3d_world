import random

from your_package.bl.osm_geo_edge import DECAL, DECAL2, DECAL3, Edge
from your_package.bl.osm_geo_trim_face import trim_rect
from your_package.bl.trim_rows import (
    ROWS,
    SIGN_BAND_ROWS,
    SIGN_BOARD_ROWS,
    SIGN_INNER_ROWS,
    SIGN_TALL_ROW,
)

BAND_CELL_M = ROWS[SIGN_BAND_ROWS[0]].cell_m or 2.0
BOARD_ASPECT = 2.0
INNER_W = 0.625
INNER_H = 0.5
TALL_ASPECT = 4.0
Cell = tuple[str, int]


def cells_in(row: str) -> int:
    r = ROWS[row]
    assert r.cell_m is not None
    return round(r.span_m / r.cell_m)


def band_groups(length: float, near: bool, rng: random.Random) -> list[int]:
    n = max(1, round(length / BAND_CELL_M))
    if not near:
        return [n]
    groups: list[int] = []
    rem = n
    while rem > 0:
        g = min(rem, rng.choice((2, 3)))
        if rem - g == 1:
            g = rem
        groups.append(g)
        rem -= g
    return groups


def pick_run(
    rng: random.Random, rows: tuple[str, ...], n: int, used: set[Cell], prev: set[Cell]
) -> tuple[str, int]:
    per = cells_in(rows[0])
    starts = range(0, per - n + 1) if n <= per else range(1)
    options = [(r, s) for r in rows for s in starts]

    def cells(o: tuple[str, int]) -> set[Cell]:
        return {(o[0], (o[1] + k) % per) for k in range(n)}

    fresh = [o for o in options if not cells(o) & used]
    apart = [o for o in options if not cells(o) & prev]
    row, start = rng.choice(fresh or apart or options)
    used.update(cells((row, start)))
    return row, start


def tex_range(row: str, start: int, n: int) -> tuple[float, float]:
    cell = ROWS[row].cell_m or 1.0
    return start * cell, (start + n) * cell


def sign_band(e: Edge, z0: float, z1: float) -> None:
    signs = e.plan.signs
    groups = band_groups(e.length, e.near, e.rng)
    total = sum(groups)
    used: set[Cell] = set()
    k = e.rng.randrange(len(signs)) if e.near else 0
    u = 0.0
    prev: set[Cell] = set()
    for g in groups:
        row, start = pick_run(e.rng, SIGN_BAND_ROWS, g, used, prev)
        prev = {(row, (start + j) % cells_in(row)) for j in range(g)}
        w = e.length * g / total
        trim_rect(e, u, u + w, z0, z1, DECAL, row, signs[k % len(signs)], tex_range(row, start, g))
        u += w
        k += 1


def wall_sign(e: Edge, g: float, fh: float, upper: int) -> None:
    avail = min(fh * 2.0, e.roof_z - g - 1.0)
    pw = min(e.rng.uniform(6.4, 9.6), e.length - 2.0)
    ph = min(pw / BOARD_ASPECT, avail)
    pw = ph * BOARD_ASPECT
    u0 = e.rng.uniform(1.0, e.length - pw - 1.0)
    z0 = g + fh * min(1.0, max(0.0, upper - 2.0)) + 0.4 + (avail - ph) / 2
    signs = e.plan.signs
    used: set[Cell] = set()
    row, start = pick_run(e.rng, SIGN_BOARD_ROWS, 1, used, set())
    trim_rect(e, u0, u0 + pw, z0, z0 + ph, DECAL2, row, signs[0], tex_range(row, start, 1))
    iw, ih = pw * INNER_W, ph * INNER_H
    row, start = pick_run(e.rng, SIGN_INNER_ROWS, 1, used, set())
    iu, iz = u0 + (pw - iw) / 2, z0 + (ph - ih) / 2
    trim_rect(e, iu, iu + iw, iz, iz + ih, DECAL3, row, signs[2], tex_range(row, start, 1))


def tall_sign(e: Edge, g: float, fh: float, upper: int) -> None:
    scale = e.rng.uniform(0.9, 1.15)
    avail = fh * min(upper, 3) - 0.6
    scale = min(scale, avail / TALL_ASPECT)
    w = scale
    u = e.rng.uniform(1.0 + w / 2, e.length - 1.0 - w / 2)
    z0 = g + 0.3
    start = e.rng.randrange(cells_in(SIGN_TALL_ROW))
    trim_rect(
        e,
        u - w / 2,
        u + w / 2,
        z0,
        z0 + w * TALL_ASPECT,
        DECAL3,
        SIGN_TALL_ROW,
        e.plan.signs[1],
        tex_range(SIGN_TALL_ROW, start, 1),
    )
