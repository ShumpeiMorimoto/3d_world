import math

Pt = tuple[float, float]


def rrect(x0: float, x1: float, z0: float, z1: float, c: float) -> list[Pt]:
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


def arc(cx: float, cy: float, r: float, a0: float, a1: float, n: int) -> list[Pt]:
    return [
        (cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
        for i in range(n + 1)
    ]
