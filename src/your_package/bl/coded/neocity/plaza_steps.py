from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("plaza_steps", "structure", (12.0, 6.0, 2.7), symmetric=True)


def build(k: Kit) -> None:
    for i in range(8):
        k.box(0, 0.35 * i, 0, 11, 6 - 0.7 * i, 0.3 * (i + 1), "pearl" if i % 2 else "silver")
        k.box(0, -3.0 + 0.7 * i - 0.02, 0.3 * (i + 1) - 0.1, 10.6, 0.04, 0.06, "cyan")
    for sx in (-1, 1):
        k.extrude(
            [(-3.0, 0.0), (3.0, 0.0), (3.0, 2.7), (-3.0, 0.5)],
            "yz",
            sx * 5.75 - 0.25,
            sx * 5.75 + 0.25,
            "steel",
        )
        k.box(sx * 5.75, 1.5, 2.7, 0.9, 1.8, 0.3, "lime", bevel=0.05)
