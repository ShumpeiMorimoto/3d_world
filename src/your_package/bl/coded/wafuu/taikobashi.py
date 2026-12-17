from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("taikobashi", "structure", (8.4, 3.4, 3.2), symmetric=True)
HALF = 1.7
XS = [-4.0 + i for i in range(9)]


def arc(x: float) -> float:
    return 0.45 + 1.75 * (1 - (x / 4.0) ** 2)


def build(k: Kit) -> None:
    deck = [(x, arc(x)) for x in XS] + [(x, arc(x) - 0.3) for x in reversed(XS)]
    k.extrude(deck, "xz", -HALF, HALF, "red")
    for s in (-1, 1):
        k.box(s * 3.8, 0, 0, 0.8, 2 * HALF, 0.4, "gray")
        rail = [(x, arc(x) + 0.85) for x in XS] + [(x, arc(x) + 0.72) for x in reversed(XS)]
        k.extrude(rail, "xz", HALF - 0.1 if s > 0 else -HALF, HALF if s > 0 else -HALF + 0.1, "red")
        for x in (-3.6, -1.8, 0, 1.8, 3.6):
            k.cyl(x, s * (HALF - 0.05), arc(x), 0.08, 0.95, "dbrown", seg=6)
            k.cyl(
                x,
                s * (HALF - 0.05),
                arc(x) + 0.95,
                0.11,
                0.06,
                "orange",
                seg=6,
            )
