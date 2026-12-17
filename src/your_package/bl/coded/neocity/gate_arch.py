import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("gate_arch", "structure", (14.0, 2.0, 11.0), symmetric=True)


def arc(rx: float, rz: float, n: int = 8) -> list[tuple[float, float]]:
    return [
        (rx * math.cos(math.pi * i / n), 8.0 + rz * math.sin(math.pi * i / n)) for i in range(n + 1)
    ]


def build(k: Kit) -> None:
    for sx in (-1, 1):
        k.box(sx * 6.2, 0, 0, 2.0, 2.2, 0.6, "steel", bevel=0.05)
        k.box(sx * 6.2, 0, 0.6, 1.6, 1.8, 7.4, "pearl", bevel=0.08)
        k.box(sx * 6.2, -0.92, 3.6, 1.0, 0.04, 0.5, "magenta")
        k.box(sx * 5.4, 0, 0.6, 0.06, 1.9, 7.4, "cyan")
    k.extrude(arc(7.0, 3.0) + arc(5.4, 2.2)[::-1], "xz", -0.9, 0.9, "pearl")
    k.extrude(arc(5.4, 2.2) + arc(5.0, 1.8)[::-1], "xz", -0.95, 0.95, "cyan")
