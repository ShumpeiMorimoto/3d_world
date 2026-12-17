from math import isnan, nan

Grid = list[float]


def fill_holes(values: Grid, nx: int, ny: int) -> Grid:
    """Replace NaN by the mean of valid 8-neighbours, ring by ring."""
    out = list(values)
    if all(isnan(v) for v in out):
        raise ValueError("no valid height at all")
    while any(isnan(v) for v in out):
        snap = list(out)
        for j in range(ny):
            for i in range(nx):
                if not isnan(snap[j * nx + i]):
                    continue
                acc = [
                    snap[jj * nx + ii]
                    for jj in range(max(0, j - 1), min(ny, j + 2))
                    for ii in range(max(0, i - 1), min(nx, i + 2))
                    if not isnan(snap[jj * nx + ii])
                ]
                if acc:
                    out[j * nx + i] = sum(acc) / len(acc)
    return out


def _window(values: Grid, nx: int, ny: int, i: int, j: int, r: int) -> Grid:
    return [
        values[jj * nx + ii]
        for jj in range(max(0, j - r), min(ny, j + r + 1))
        for ii in range(max(0, i - r), min(nx, i + r + 1))
    ]


def median_filter(values: Grid, nx: int, ny: int, radius: int) -> Grid:
    if radius <= 0:
        return list(values)
    out = [nan] * len(values)
    for j in range(ny):
        for i in range(nx):
            w = sorted(_window(values, nx, ny, i, j, radius))
            out[j * nx + i] = w[len(w) // 2]
    return out


def box_filter(values: Grid, nx: int, ny: int, radius: int) -> Grid:
    if radius <= 0:
        return list(values)
    out = [nan] * len(values)
    for j in range(ny):
        for i in range(nx):
            w = _window(values, nx, ny, i, j, radius)
            out[j * nx + i] = sum(w) / len(w)
    return out


def smooth(values: Grid, nx: int, ny: int, median_r: int, box_r: int, passes: int) -> Grid:
    out = median_filter(values, nx, ny, median_r)
    for _ in range(passes):
        out = box_filter(out, nx, ny, box_r)
    return out


def gradients(values: Grid, nx: int, ny: int, step: float) -> Grid:
    """Slope magnitude (rise/run) per node by central differences."""
    out = [0.0] * len(values)
    for j in range(ny):
        for i in range(nx):
            i0, i1 = max(i - 1, 0), min(i + 1, nx - 1)
            j0, j1 = max(j - 1, 0), min(j + 1, ny - 1)
            dx = (values[j * nx + i1] - values[j * nx + i0]) / ((i1 - i0) * step)
            dy = (values[j1 * nx + i] - values[j0 * nx + i]) / ((j1 - j0) * step)
            out[j * nx + i] = (dx * dx + dy * dy) ** 0.5
    return out
