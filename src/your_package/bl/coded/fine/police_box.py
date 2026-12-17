import math

from your_package.bl.coded.fine._color_panel import Frame, panel
from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._street_parts import rail
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import band, openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("police_box", "building", (5.2, 4.7, 3.5), grade="fine")

Z0 = 0.3


def _window(k: Kit, side: str, plane: float, c: float, w: float) -> None:
    openings(k, side, plane, [c], 1.2, w, 1.2, "steel", "glass_dk")
    sx = {"left": -1, "right": 1}.get(side, 0)
    sy = -1 if side == "front" else 1 if side == "back" else 0
    x, y = (plane, c) if sx else (c, plane)
    if sx:
        k.box(x + sx * 0.1, y, 1.77, 0.03, 0.04, 1.2, "steel")
        k.box(x + sx * 0.1, y, 2.37, 0.03, w, 0.04, "steel")
        k.box(x + sx * 0.1, y, 1.2, 0.2, w + 0.3, 0.07, "pearl", bevel=0.015)
    else:
        k.box(x, y + sy * 0.1, 1.2, w, 0.03, 0.04, "steel")
        k.box(x, y + sy * 0.1, 1.8, 0.04, 0.03, 1.2, "steel")
        k.box(x, y + sy * 0.1, 1.2, w + 0.3, 0.2, 0.07, "pearl", bevel=0.015)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 5.1, 4.1, Z0, "curb", bevel=0.02)
    k.box(0, 0, Z0, 5.0, 4.0, 2.6, "plaster", bevel=0.03)
    k.extrude(rrect(-2.6, 2.6, -2.38, 2.1, 0.2), "xy", 2.9, 3.1, "navy", bevel=0.03)
    k.box(0, 0, 3.1, 4.6, 3.6, 0.4, "navy", top=(1.8, 0.4))
    k.lathe(
        [(0.0, 0.0), (0.22, 0.0), (0.22, 0.04), (0.2, 0.12), (0.12, 0.24), (0.0, 0.28)],
        "red",
        seg=10,
        at=(0, -1.0, 3.22),
    )
    k.cyl(0, -1.0, 3.18, 0.26, 0.06, "steel", seg=10)
    for side, plane, along in (
        ("front", -2.0, 5.0),
        ("left", -2.5, 4.0),
        ("right", 2.5, 4.0),
        ("back", 2.0, 5.0),
    ):
        band(k, side, plane, along, 2.45, 0.3, "blue")
    openings(k, "front", -2.0, [0.0], Z0, 1.7, 2.1, "steel", "glass_dk")
    k.box(0, -2.1, Z0 + 0.02, 0.05, 0.03, 2.1, "steel")
    k.box(0, -2.1, 1.2, 1.7, 0.03, 0.04, "steel")
    for sx in (-1, 1):
        k.box(sx * 0.12, -2.14, 1.0, 0.03, 0.04, 0.3, "silver")
        k.box(sx * 0.4, -2.1, Z0, 0.7, 0.03, 0.4, "steel")
    _window(k, "front", -2.0, -1.95, 0.8)
    _window(k, "front", -2.0, 1.95, 0.8)
    _window(k, "left", -2.5, -1.0, 1.0)
    _window(k, "right", 2.5, -0.8, 1.0)
    _window(k, "right", 2.5, 0.8, 1.0)
    for c in (-1.4, 0.0, 1.4):
        _window(k, "back", 2.0, c, 0.9)
    panel(
        k,
        Frame(-2.5, 0.9, -math.pi / 2),
        -0.07,
        -1,
        0.8,
        1.35,
        0.6,
        5,
        ("navy", "pearl", "yellow", "red"),
        ("pearl", "navy"),
        n=5,
        gap=0.03,
    )
    k.box(-2.54, 0.9, 1.25, 0.08, 0.95, 0.07, "steel")
    k.box(-2.54, 0.9, 2.0, 0.08, 0.95, 0.06, "steel")
    k.box(-2.54, 0.9, 1.25, 0.08, 0.06, 0.8, "steel")
    k.box(-2.54, 1.37, 1.25, 0.08, 0.06, 0.8, "steel")
    k.extrude(rrect(-1.7, 1.7, -2.45, -2.0, 0.12), "xy", 2.6, 2.7, "navy", bevel=0.015)
    for sx in (-1, 1):
        k.lathe(
            [(0, 0), (0.1, 0), (0.1, 0.04), (0.06, 0.1), (0.05, 2.3), (0, 2.3)],
            "steel",
            seg=8,
            at=(sx * 1.6, -2.3, Z0),
        )
    k.box(0, -2.4, 0.0, 2.0, 0.3, 0.2, "curb", bevel=0.02)
    rail(k, [(-2.55, -2.3, 2.84), (2.55, -2.3, 2.84)], 0.04, "steel")
    rail(k, [(2.4, -2.3, 2.84), (2.4, -2.3, 0.35)], 0.035, "steel")
    rail(k, [(-2.55, 2.0, 2.84), (-2.55, -2.3, 2.84)], 0.04, "steel")
    k.box(0, -0.4, Z0 + 2.58, 4.9, 3.0, 0.02, "graphite")
