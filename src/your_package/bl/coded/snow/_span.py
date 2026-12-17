import math

from your_package.bl.coded.prim import Kit

Pt = tuple[float, float]


def arch_z(x: float, length: float, z_end: float, z_mid: float) -> float:
    return z_end + (z_mid - z_end) * (1 - (2 * x / length) ** 2)


def profile(
    length: float,
    z_end: float,
    z_mid: float,
    lo: float,
    hi: float,
    n: int = 8,
    x0: float | None = None,
) -> list[Pt]:
    """Closed (x, z) strip following the arched deck line, from z-lo up to z+hi."""
    half = length / 2 if x0 is None else x0
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    top = [(x, arch_z(x, length, z_end, z_mid) + hi) for x in xs]
    bot = [(x, arch_z(x, length, z_end, z_mid) - lo) for x in reversed(xs)]
    return top + bot


def arc_pts(half: float, height: float, n: int = 8) -> list[Pt]:
    return [
        (half * math.cos(math.pi * i / n), height * math.sin(math.pi * i / n)) for i in range(n + 1)
    ]


def strip(k: Kit, pts: list[Pt], y: float, t: float, color: str) -> None:
    k.extrude(pts, "xz", y - t / 2, y + t / 2, color)
