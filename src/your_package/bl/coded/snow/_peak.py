import math
import random

from your_package.bl.coded.prim import Kit

Pts = list[tuple[float, float, float]]


def _ring(
    rnd: random.Random, n: int, rx: float, ry: float, z: float, jit: float, cx: float, cy: float
) -> Pts:
    out: Pts = []
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.25, 0.25)) / n
        s = 1 + rnd.uniform(-jit, jit)
        out.append(
            (
                cx + rx * s * math.cos(a),
                cy + ry * s * math.sin(a),
                z + rnd.uniform(-jit, jit) * z * 0.3,
            )
        )
    return out


def summit(
    k: Kit, seed: int, w: float, d: float, h: float, cx: float = 0.0, cy: float = 0.0
) -> None:
    rnd = random.Random(seed)
    base = _ring(rnd, 13, w / 2, d / 2, 0.0, 0.16, cx, cy)
    base = [(x, y, 0.0) for x, y, _ in base]
    body = [
        *base,
        *_ring(rnd, 11, w * 0.36, d * 0.36, h * 0.3, 0.2, cx, cy),
        *_ring(rnd, 8, w * 0.2, d * 0.2, h * 0.58, 0.25, cx, cy),
    ]
    k.hull(body, "stone", "stone", "rock_dk", split=(2.0, 0.05))
    cap = [
        *_ring(rnd, 11, w * 0.37, d * 0.37, h * 0.4, 0.14, cx, cy),
        *_ring(rnd, 8, w * 0.2, d * 0.2, h * 0.7, 0.3, cx, cy),
        (cx + rnd.uniform(-0.03, 0.03) * w, cy + rnd.uniform(-0.03, 0.03) * d, h),
    ]
    k.hull(cap, "snow", "snow", "snow_sh", split=(-2.0, -3.0))
