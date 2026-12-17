from math import hypot

from your_package.bl.osm_ground import Ground
from your_package.osm.elev_field import HeightField
from your_package.osm.elev_smooth import box_filter

Point = tuple[float, float]

RAIL_BAND_M = 25.0
PIT_FLOOR_M = -2.5
FINAL_BOX_RADIUS = 2
FINAL_BOX_PASSES = 1
FILL_TOLERANCE_M = 1e-3
FILL_MAX_SWEEPS = 4000
SOR_OMEGA = 1.85


def _band_mask(field: HeightField, rails: list[tuple[Point, ...]], band: float) -> list[bool]:
    mask = [False] * (field.nx * field.ny)
    for line in rails:
        for a, b in zip(line, line[1:], strict=False):
            lo_x, hi_x = min(a[0], b[0]) - band, max(a[0], b[0]) + band
            lo_y, hi_y = min(a[1], b[1]) - band, max(a[1], b[1]) + band
            i0 = max(0, int((lo_x - field.x0) // field.step))
            i1 = min(field.nx - 1, int((hi_x - field.x0) // field.step) + 1)
            j0 = max(0, int((lo_y - field.y0) // field.step))
            j1 = min(field.ny - 1, int((hi_y - field.y0) // field.step) + 1)
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg2 = dx * dx + dy * dy
            for j in range(j0, j1 + 1):
                py = field.y0 + j * field.step
                for i in range(i0, i1 + 1):
                    px = field.x0 + i * field.step
                    t = 0.0 if seg2 < 1e-12 else ((px - a[0]) * dx + (py - a[1]) * dy) / seg2
                    t = max(0.0, min(1.0, t))
                    if hypot(px - a[0] - t * dx, py - a[1] - t * dy) <= band:
                        mask[j * field.nx + i] = True
    return mask


def _fill_masked(values: list[float], mask: list[bool], nx: int, ny: int) -> list[float]:
    out = list(values)
    free = [k for k, m in enumerate(mask) if m]
    known = [v for v, m in zip(out, mask, strict=True) if not m]
    if not free or not known:
        return out
    mean = sum(known) / len(known)
    for k in free:
        out[k] = mean
    for _ in range(FILL_MAX_SWEEPS):
        worst = 0.0
        for k in free:
            j, i = divmod(k, nx)
            nb = []
            if i > 0:
                nb.append(out[k - 1])
            if i < nx - 1:
                nb.append(out[k + 1])
            if j > 0:
                nb.append(out[k - nx])
            if j < ny - 1:
                nb.append(out[k + nx])
            new = out[k] + SOR_OMEGA * (sum(nb) / len(nb) - out[k])
            worst = max(worst, abs(new - out[k]))
            out[k] = new
        if worst < FILL_TOLERANCE_M:
            break
    return out


def shape_field(
    raw: HeightField,
    rails: list[tuple[Point, ...]],
    band_m: float = RAIL_BAND_M,
    pit_floor_m: float = PIT_FLOOR_M,
) -> HeightField:
    base = raw.at(0.0, 0.0)
    vals = [v - base for v in raw.values]
    vals = _fill_masked(vals, _band_mask(raw, rails, band_m), raw.nx, raw.ny)
    vals = [max(v, pit_floor_m) for v in vals]
    for _ in range(FINAL_BOX_PASSES):
        vals = box_filter(vals, raw.nx, raw.ny, FINAL_BOX_RADIUS)
    return HeightField(raw.x0, raw.y0, raw.step, raw.nx, raw.ny, tuple(vals))


def shaped_ground(raw: HeightField, rails: list[tuple[Point, ...]]) -> Ground:
    return Ground(shape_field(raw, rails))
