from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("track_span", "structure", (12.0, 4.4, 8.8), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.6, 1.6, 6.2, "silver", bevel=0.08)
    k.box(0, 0, 6.2, 1.8, 4.4, 1.0, "pearl", bevel=0.08)
    k.box(0, 0, 7.2, 12, 3.8, 0.9, "silver")
    for sy in (-1, 1):
        k.box(0, sy * 1.8, 8.1, 12, 0.2, 0.7, "pearl")
        k.box(0, sy * 1.91, 7.45, 12, 0.04, 0.2, "cyan")
        k.box(0, sy * 0.7, 8.1, 12, 0.12, 0.14, "steel")
    k.box(0, 0, 8.1, 12, 1.6, 0.06, "graphite")
    for x in (-5.5, 0.0, 5.5):
        k.box(x, 0, 8.16, 0.3, 2.2, 0.05, "steel")
