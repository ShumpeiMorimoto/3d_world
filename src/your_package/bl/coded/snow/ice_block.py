from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("ice_block", "rock", (2.2, 1.7, 2.3))


def build(k: Kit) -> None:
    k.hull(
        rock_points(14, (2.2, 1.7, 1.2), 12, rough=0.15),
        "ice",
        "glass",
        "glass_dk",
        split=(0.7, 0.2),
    )
    for x, y, r, h, c in (
        (-0.5, 0.2, 0.35, 2.1, "glass"),
        (0.5, -0.3, 0.28, 1.6, "ice"),
        (0.2, 0.5, 0.2, 1.4, "glass_dk"),
    ):
        k.cyl(x, y, 0.2, r, h, c, seg=6, r2=r * 0.35)
    k.box(0.1, -0.6, 0, 1.0, 0.5, 0.2, "snow", top=(0.6, 0.3))
