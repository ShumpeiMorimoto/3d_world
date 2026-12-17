from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("stone_wall", "structure", (4.0, 0.9, 1.5))


def build(k: Kit) -> None:
    xs = (-1.5, -0.1, 1.2)
    ws = (1.3, 1.3, 1.5)
    for i, (x, w) in enumerate(zip(xs, ws, strict=True)):
        k.box(x, 0, 0, w, 0.8, 0.55, "stone" if i != 1 else "rock_dk", bevel=0.03)
        k.box(
            x + 0.5 * (-1) ** i,
            0,
            0.55,
            w * 0.8,
            0.76,
            0.35,
            "rock_dk" if i != 1 else "stone",
            bevel=0.03,
        )
    k.box(0.1, 0, 0.9, 3.6, 0.8, 0.28, "stone", bevel=0.03)
    k.box(0.0, 0, 1.15, 3.9, 0.9, 0.18, "snow", top=(3.6, 0.7))
    k.box(-1.2, 0, 1.3, 1.2, 0.8, 0.2, "snow", top=(0.7, 0.5))
    k.box(1.1, 0, 1.3, 1.4, 0.8, 0.14, "snow", top=(0.9, 0.5))
