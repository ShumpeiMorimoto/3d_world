from your_package.bl.coded.cove._rock import DARK, LIGHT, MID, chunk
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("sea_arch", "rock", (12.0, 5.0, 8.4))


def build(k: Kit) -> None:
    outer = [
        (-6, 0),
        (-6, 3),
        (-5.2, 6),
        (-3, 7.4),
        (0, 7.6),
        (3, 7.2),
        (5.2, 6),
        (6, 3),
        (6, 0),
        (3.0, 0),
        (3.0, 3.5),
        (2, 5),
        (0, 5.6),
        (-2, 5),
        (-3, 3.5),
        (-3, 0),
    ]
    k.extrude(outer, "xz", -2.3, 2.3, MID)
    chunk(k, 41, (6.4, 4.2, 1.8), at=(-0.4, 0.0, 6.6), n=18, lean=(0.15, 0.0))
    chunk(k, 42, (2.8, 4.2, 3.4), at=(-4.7, -0.2, 3.4), n=14)
    chunk(k, 43, (2.6, 4.2, 3.0), at=(4.7, 0.2, 3.6), n=14)
    k.hull(rock_points(44, (3.2, 4.8, 2.4), 14), LIGHT, MID, DARK, at=(-4.4, 0.0, 0.0))
    k.hull(rock_points(45, (3.0, 4.6, 2.0), 14), LIGHT, MID, DARK, at=(4.5, 0.0, 0.0))
