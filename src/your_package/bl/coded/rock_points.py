import math
import random

Point = tuple[float, float, float]


def rock_points(
    seed: int,
    size: tuple[float, float, float],
    n: int = 16,
    lean: tuple[float, float] = (0.0, 0.0),
    rough: float = 0.22,
) -> list[Point]:
    """Seeded jittered-ellipsoid cloud, flat base z=0, bbox exactly size (x, y centred)."""
    rnd = random.Random(seed)
    raw: list[Point] = []
    for _ in range(n):
        u = rnd.uniform(-1.0, 1.0)
        a = rnd.uniform(0.0, 2 * math.pi)
        s = math.sqrt(1 - u * u)
        r = 1 - rnd.uniform(0.0, rough)
        x, y, z = r * s * math.cos(a), r * s * math.sin(a), r * u
        raw.append((x + lean[0] * max(z, 0.0), y + lean[1] * max(z, 0.0), max(z, 0.0)))
    xs, ys, zs = zip(*raw, strict=True)
    w, d, h = size
    x0, x1, y0, y1, z1 = min(xs), max(xs), min(ys), max(ys), max(zs)
    return [
        (
            (x - x0) / max(x1 - x0, 1e-9) * w - w / 2,
            (y - y0) / max(y1 - y0, 1e-9) * d - d / 2,
            z / max(z1, 1e-9) * h,
        )
        for x, y, z in raw
    ]
