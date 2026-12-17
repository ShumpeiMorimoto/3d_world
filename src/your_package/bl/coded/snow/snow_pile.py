from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points
from your_package.bl.coded.spec import Spec

SPEC = Spec("snow_pile", "prop", (2.0, 1.5, 1.3))


def build(k: Kit) -> None:
    k.hull(rock_points(11, (1.9, 1.4, 0.9), 24, rough=0.35), "snow", "snow_sh", "snow_sh")
    k.hull(
        rock_points(5, (0.9, 0.8, 0.6), 14, rough=0.3),
        "snow",
        "snow_sh",
        "snow_sh",
        at=(-0.4, 0.2, 0.5),
    )
    k.extrude(
        [(-0.5, 0.4), (-0.42, 0.4), (-0.05, 1.3), (-0.13, 1.3)],
        "xz",
        -0.04,
        0.04,
        "log",
        at=(0.5, 0.0),
    )
    k.box(0.52, 0, 0.95, 0.4, 0.05, 0.3, "slate", rz=0.0)
