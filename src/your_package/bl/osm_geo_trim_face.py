from math import ceil

from your_package.bl.osm_geo_edge import Edge
from your_package.bl.trim_rows import ROWS

MIN_SIDE_M = 0.02
MAX_SEG_M = 3.6


def fit_cells(row_name: str, length: float, first_cell: int) -> tuple[float, float]:
    """Texture-metre range that holds a whole number of cells across `length`."""
    row = ROWS[row_name]
    assert row.cell_m is not None
    n = max(1, round(length / row.cell_m))
    start = (first_cell % round(row.span_m / row.cell_m)) * row.cell_m
    return start, start + n * row.cell_m


def cell_count(row_name: str) -> int:
    row = ROWS[row_name]
    assert row.cell_m is not None
    return round(row.span_m / row.cell_m)


def trim_rect(
    e: Edge,
    u0: float,
    u1: float,
    z0: float,
    z1: float,
    off: float,
    row: str,
    tint: str | None,
    tex: tuple[float, float],
    vr: tuple[float, float] = (0.0, 1.0),
) -> None:
    if u1 - u0 < MIN_SIDE_M or z1 - z0 < MIN_SIDE_M:
        return
    nx, ny = e.dy, -e.dx
    pts = [
        (e.ax + e.dx * u + nx * off, e.ay + e.dy * u + ny * off, z)
        for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))
    ]
    e.buf.trim.quad(pts, row, (tex[0], tex[1], tex[1], tex[0]), (vr[0], vr[0], vr[1], vr[1]), tint)


def wall_segments(z0: float, z1: float) -> list[tuple[float, float]]:
    n = max(1, ceil((z1 - z0) / MAX_SEG_M - 0.25))
    return [(z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n) for k in range(n)]
