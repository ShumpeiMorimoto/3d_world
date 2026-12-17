import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import band, openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("station", "building", (24.0, 16.0, 12.0))


def vault(r: float, z0: float, rise: float, n: int = 10) -> list[tuple[float, float]]:
    top = [
        (-r * math.cos(math.pi * i / n), z0 + rise * math.sin(math.pi * i / n))
        for i in range(n + 1)
    ]
    inner = [(x * 0.92, z - 0.5) for x, z in reversed(top)]
    return top + inner


def build(k: Kit) -> None:
    k.box(0, 0, 0, 22, 14, 5.0, "silver", bevel=0.05)
    k.extrude(vault(12, 5.0, 7.0), "xz", -8, 8, "pearl")
    k.extrude(vault(12, 5.0, 7.0)[11:], "xz", -8.08, -7.9, "glass")
    k.extrude(vault(12, 5.0, 7.0)[11:], "xz", 7.9, 8.08, "glass")
    k.box(0, -7.1, 0.0, 14, 0.2, 5.0, "glass_dk")
    for x in (-7, -5.25, -3.5, -1.75, 0, 1.75, 3.5, 5.25, 7):
        k.box(x, -7.25, 0.0, 0.22, 0.12, 5.0, "graphite")
    k.box(0, -7.25, 2.6, 14.0, 0.12, 0.16, "graphite")
    k.box(0, -7.25, 0.0, 14.0, 0.12, 0.8, "graphite")
    openings(k, "front", -7.0, [-9.0, 9.0], 0.0, 2.2, 3.0, "graphite", "glass")
    k.box(0, -8.4, 4.3, 24.0, 2.8, 0.35, "cyan")
    k.box(0, -7.2, 5.3, 8.0, 0.1, 0.9, "magenta")
    band(k, "back", 7.0, 20.0, 1.0, 2.6, "glass_dk")
    openings(k, "back", 7.0, [-6, 0, 6], 0.0, 2.4, 3.4, "graphite", "glass")
    for side, plane in (("left", -11.0), ("right", 11.0)):
        band(k, side, plane, 11.0, 1.2, 2.2, "glass_dk")
        openings(k, side, plane, [-4.0, 4.0], 0.0, 1.8, 3.0, "graphite", "glass")
    for x in (-10, 10):
        k.box(x, -8.4, 0.0, 0.5, 0.5, 4.3, "steel")
    k.box(0, 0, 11.0, 1.0, 14, 0.5, "steel")
