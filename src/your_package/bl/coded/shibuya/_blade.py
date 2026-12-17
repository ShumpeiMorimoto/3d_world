import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint


def blade(
    k: Kit,
    d: float,
    h: float,
    seed: int,
    colors: tuple[str, ...],
    accents: tuple[str, str],
    n: int,
) -> None:
    k.box(0, 0, 0, 0.3, d, h, "graphite")
    for z in (0.3, h - 0.6):
        k.box(0, d / 2 - 0.2, z, 0.2, 0.4, 0.3, "steel")
    for sign, rz in ((1, -math.pi / 2), (-1, math.pi / 2)):
        paint(
            k,
            Frame(0.0, 0.0, rz),
            0.15,
            1,
            d - 0.1,
            0.1,
            h - 0.2,
            seed + sign,
            colors,
            accents,
            n=n,
        )
