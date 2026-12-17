from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bridge_wood", "structure", (8.6, 2.54, 2.5))
XS = [-4.0 + i for i in range(9)]


def arc(x: float) -> float:
    return 0.5 + 0.8 * (1 - (x / 4.0) ** 2)


def build(k: Kit) -> None:
    for s in (-1, 1):
        k.box(s * 3.9, 0, 0, 0.8, 2.4, 0.5, "stone")
    for i in range(8):
        a, b = XS[i], XS[i + 1]
        k.extrude(
            [(a, arc(a)), (b, arc(b)), (b, arc(b) - 0.25), (a, arc(a) - 0.25)],
            "xz",
            -1.2,
            1.2,
            "plank" if i % 2 else "driftwood",
        )
    for s in (-1, 1):
        for i in range(8):
            a, b = XS[i], XS[i + 1]
            k.extrude(
                [(a, arc(a) + 0.9), (b, arc(b) + 0.9), (b, arc(b) + 0.98), (a, arc(a) + 0.98)],
                "xz",
                s * 1.2 - 0.04,
                s * 1.2 + 0.04,
                "rope",
            )
        for x in (-4.0, -2.0, 0.0, 2.0, 4.0):
            k.cyl(x, s * 1.2, arc(x), 0.08, 1.4 if x in (-4.0, 4.0) else 1.2, "dbrown", seg=6)
    for x in (-2.0, 2.0):
        for y in (-1.0, 1.0):
            k.cyl(x, y, 0, 0.14, arc(x) - 0.25, "dbrown", seg=6)
