from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("subway_entrance", "structure", (3.2, 6.4, 3.1))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 3.2, 6.2, 0.1, "graphite")
    for i in range(10):
        k.box(0, -2.6 + 0.5 * i, 0.1, 2.2, 0.16, 0.03, "pearl")
    for sx in (-1, 1):
        k.box(sx * 1.5, 0, 0.1, 0.06, 5.9, 2.4, "glass")
        k.box(sx * 1.2, 0, 0.1, 0.05, 5.4, 0.9, "steel")
        for i in range(5):
            k.box(sx * 1.5, -2.9 + 1.45 * i, 0.1, 0.12, 0.12, 2.5, "steel")
    k.box(0, 2.95, 0.1, 3.0, 0.1, 2.4, "steel")
    k.box(0, 0, 2.6, 3.2, 6.4, 0.2, "pearl", top=(3.0, 6.2))
    k.box(0, -2.95, 2.45, 3.0, 0.12, 0.16, "steel")
    k.box(0, -3.0, 2.8, 3.1, 0.3, 0.3, "blue")
    paint(
        k,
        Frame(),
        -3.15,
        -1,
        2.9,
        2.82,
        0.26,
        3,
        ("blue", "yellow", "pearl"),
        ("yellow", "pearl"),
        n=4,
        gap=0.02,
    )
