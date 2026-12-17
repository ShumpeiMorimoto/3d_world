from your_package.bl.osm_ground import Ground
from your_package.osm.elev_field import HeightField


def field(fn, half: float = 100.0, step: float = 5.0) -> HeightField:
    n = int(2 * half / step) + 1
    vals = tuple(fn(-half + i * step, -half + j * step) for j in range(n) for i in range(n))
    return HeightField(-half, -half, step, n, n, vals)


def tilted(slope: float = 0.05, base: float = 10.0) -> HeightField:
    return field(lambda x, y: base + slope * x)


def tilted_ground(slope: float = 0.05) -> Ground:
    f = tilted(slope, 0.0)
    return Ground(f)
