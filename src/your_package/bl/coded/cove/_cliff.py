from your_package.bl.coded.cove._rock import DARK, LIGHT, MID, chunk
from your_package.bl.coded.prim import Kit

BASE = [
    (-4, 3, 0), (4, 3, 0), (-4, -3.0, 0), (4, -2.6, 0), (-1.5, -3.5, 0), (2, -3.3, 0),
    (-4, 3, 5.8), (4, 3, 6.4), (-4, -2.4, 4.6), (4, -2.8, 5.2),
    (-2.4, 3, 7.0), (1.2, 3, 7.2), (-1.8, -1.2, 6.6), (2.2, -0.6, 6.9),
    (-1.2, -3.4, 3.6), (1.8, -3.5, 4.4),
]  # fmt: skip


def variant(
    k: Kit,
    zs: float,
    mirror: bool,
    seeds: tuple[int, int, int],
    front_pull: float = 0.0,
) -> None:
    sx = -1.0 if mirror else 1.0
    pts = [
        (x * sx, y + (front_pull if y < -3.2 and z > 0 else 0.0), z * zs if z > 0 else 0.0)
        for x, y, z in BASE
    ]
    k.hull(pts, LIGHT, MID, DARK)
    chunk(k, seeds[0], (2.6, 2.4, 1.2), at=(1.0 * sx, 0.4, 5.6 * zs), n=12)
    chunk(k, seeds[1], (2.6, 1.4, 2.6), at=(-2.4 * sx, -2.6, 0.0), n=12)
    chunk(k, seeds[2], (3.0, 1.6, 2.2), at=(1.6 * sx, -2.7, 0.0), n=12)
