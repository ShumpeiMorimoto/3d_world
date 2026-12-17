from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("info_board", "prop", (1.5, 0.3, 2.15))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 0.6, 0.08, 0, 0.1, 0.1, 1.9, "graphite")
    k.box(0, 0, 0.85, 1.4, 0.12, 1.05, "steel")
    k.box(0, 0, 1.97, 1.5, 0.3, 0.1, "steel", top=(1.5, 0.25))
    k.box(0, -0.07, 0.95, 1.2, 0.02, 0.85, "pearl")
    paint(
        k,
        Frame(),
        -0.08,
        -1,
        1.15,
        0.97,
        0.8,
        8,
        ("pearl", "blue", "yellow"),
        ("red", "blue"),
        n=7,
        gap=0.02,
    )
    k.box(0, -0.1, 0.85, 1.4, 0.04, 0.08, "graphite")
