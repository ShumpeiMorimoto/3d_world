from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_arch", "structure", (9.0, 1.4, 7.6))


def build(k: Kit) -> None:
    for sx in (-1, 1):
        x = sx * 3.95
        k.box(x, 0, 0, 1.1, 1.0, 0.5, "graphite")
        k.box(x, 0, 0.5, 0.8, 0.7, 5.0, "steel")
        k.box(x, 0, 5.5, 1.0, 0.9, 0.3, "graphite")
        k.box(sx * 3.45, -0.55, 3.5, 0.08, 0.4, 0.08, "graphite")
        k.box(sx * 3.2, -0.7, 3.2, 0.3, 0.3, 0.3, "pearl")
    k.box(0, 0, 5.8, 8.6, 0.6, 1.6, "navy")
    paint(
        k,
        Frame(),
        -0.3,
        -1,
        8.2,
        5.9,
        1.4,
        12,
        ("navy", "magenta", "pearl", "yellow"),
        ("yellow", "pearl"),
        n=9,
        gap=0.04,
    )
    k.box(0, 0, 7.4, 8.8, 0.7, 0.2, "graphite")
