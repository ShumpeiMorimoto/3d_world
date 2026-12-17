from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("cliff_stairs", "structure", (4.0, 5.0, 4.6))


def build(k: Kit) -> None:
    for i in range(10):
        k.box(0, -2.25 + 0.5 * i, 0, 2.2, 0.5, 0.32 * (i + 1), "ochre" if i % 2 else "stone")
    for s in (-1, 1):
        k.extrude(
            [(-2.5, 0.0), (2.5, 0.0), (2.5, 4.2), (0.5, 3.6), (-1.0, 2.2), (-2.5, 1.0)],
            "yz",
            min(s * 1.1, s * 2.0),
            max(s * 1.1, s * 2.0),
            "rock_dk",
        )
        k.extrude(
            [(-2.3, 1.7), (2.3, 4.5 - 0.3), (2.3, 4.5 - 0.2), (-2.3, 1.8)],
            "yz",
            s * 1.15 - 0.04,
            s * 1.15 + 0.04,
            "rope",
        )
        for y in (-2.3, 0.0, 2.3):
            k.cyl(
                s * 1.15,
                y,
                0.32 * min(10, max(1, round((y + 2.25) / 0.5 + 1))),
                0.07,
                1.45,
                "dbrown",
                seg=6,
            )
