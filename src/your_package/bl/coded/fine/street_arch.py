from your_package.bl.coded.fine._color_panel import Frame, panel
from your_package.bl.coded.fine._street_parts import bulb, column
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_arch", "structure", (9.0, 1.4, 7.6), grade="fine")


def build(k: Kit) -> None:
    for sx in (-1, 1):
        x = sx * 3.95
        k.box(x, 0, 0, 1.1, 1.0, 0.3, "graphite", bevel=0.03)
        column(k, x, 0, 0.3, 5.3, 0.36, "steel", "graphite", seg=8)
        k.lathe(
            [(0.0, 0.0), (0.16, 0.06), (0.16, 0.2), (0.0, 0.26)], "pearl", seg=8, at=(x, -0.7, 3.1)
        )
        k.tube(
            [(sx * 3.5, -0.4, 3.9), (sx * 3.35, -0.6, 3.5), (sx * 3.3, -0.65, 3.35)],
            0.04,
            "graphite",
            seg=6,
        )
    k.extrude(
        [(-4.3, 5.8), (4.3, 5.8), (4.3, 7.4), (-4.3, 7.4)], "xz", -0.3, 0.3, "navy", bevel=0.04
    )
    k.box(0, -0.3, 5.8, 8.6, 0.06, 1.6, "navy")
    panel(
        k,
        Frame(),
        -0.36,
        -1,
        8.2,
        5.9,
        1.4,
        12,
        ("navy", "magenta", "pearl", "yellow"),
        ("yellow", "pearl"),
        n=8,
        gap=0.05,
    )
    for z in (5.8, 7.32):
        k.box(0, -0.34, z, 8.6, 0.08, 0.1, "graphite")
    for sx in (-1, 1):
        k.box(sx * 4.25, -0.34, 5.8, 0.1, 0.08, 1.6, "graphite")
    xs = [-4.4 + 8.8 * i / 8 for i in range(9)]
    pts = [(-4.4, 7.4), *[(x, 7.55 + 0.3 * (1 - (x / 4.4) ** 2)) for x in xs], (4.4, 7.4)]
    k.extrude(pts, "xz", -0.32, 0.32, "graphite", bevel=0.025)
    for i in range(9):
        x = -3.6 + 0.9 * i
        bulb(k, x, -0.38, 7.6 - 0.15, "yellow" if i % 2 else "pearl", 0.06)
    for sx in (-1, 1):
        k.tube([(sx * 4.1, 0, 5.4), (sx * 3.9, 0, 5.75), (sx * 3.4, 0, 5.8)], 0.07, "steel", seg=6)
