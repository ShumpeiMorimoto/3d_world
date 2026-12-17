from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("screen_giant", "structure", (19.0, 0.7, 23.0))


def build(k: Kit) -> None:
    k.box(0, 0.05, 0, 19.0, 0.5, 23.0, "steel")
    k.box(0, -0.27, 0.0, 18.6, 0.06, 4.0, "glass")
    for x in range(-8, 9, 2):
        k.box(x, -0.31, 0.0, 0.1, 0.05, 4.0, "steel")
    k.box(0, -0.27, 4.4, 17.8, 0.06, 18.2, "navy")
    paint(
        k, Frame(), -0.3, -1, 17.6, 4.5, 18.0, 7, ("navy", "magenta", "cyan", "pearl", "glass"),
        ("magenta", "cyan"), n=14,
    )  # fmt: skip
