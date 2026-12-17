from your_package.bl.coded.neocity._parts import ribbons
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings

KICK = 0.9
TRANSOM = 2.4


def storefront(k: Kit, x0: float, sw: float, front: float, awning: str) -> None:
    n = max(2, round(sw / 1.6))
    bw = sw / n
    k.box(x0 + sw / 2, front - 0.05, 0.0, sw, 0.1, KICK, "graphite")
    k.box(x0 + sw / 2, front - 0.05, TRANSOM, sw, 0.1, 0.15, "graphite")
    for i in range(n):
        cx = x0 + bw * (i + 0.5)
        k.box(cx, front - 0.03, KICK, bw - 0.1, 0.08, TRANSOM - KICK, "glass_dk")
        k.box(cx, front - 0.03, TRANSOM + 0.15, bw - 0.1, 0.08, 0.75, "glass")
    for i in range(n + 1):
        k.box(x0 + bw * i, front - 0.1, 0.0, 0.14, 0.1, 3.4, "graphite")
    for cx in (x0 + 0.9, x0 + sw - 0.9):
        k.box(cx, front - 0.5, 0.0, 1.2, 0.5, 0.45, "graphite", bevel=0.04)
        k.blob(cx, front - 0.5, 0.65, 0.5, 0.25, 0.3, "lime")
    stripes = n + 1
    span = sw + 2.0
    for i in range(stripes):
        a = x0 - 0.4 + span * i / stripes
        pts = [(front, 3.5), (front - 1.6, 3.2), (front - 1.6, 3.0), (front, 3.3)]
        k.extrude(pts, "yz", a, a + span / stripes, awning if i % 2 == 0 else "pearl")


def shop(k: Kit, w: float, d: float, floors: int, wall: str, accent: str, awning: str) -> None:
    front = -d / 2
    top = 3.6 + 4.0 * floors
    pier = "pearl" if wall == "silver" else "silver"
    k.box(0, 0, 0, w, d, 3.6, "silver", bevel=0.05)
    k.box(0, 0, 3.6, w, d, top - 3.6, wall, bevel=0.05)
    for i in range(floors):
        ribbons(k, w, d, 4.6 + 4.0 * i, 1.8, "glass", pitch=2.2, pier=pier)
    sw = w - 4.6
    storefront(k, -w / 2 + 0.6, sw, front, awning)
    openings(k, "front", front, [w / 2 - 1.5], 0.0, 1.9, 2.4, awning, "glass")
    k.box(0, front - 0.03, 3.6, w + 0.2, 0.08, 0.9, "graphite")
    k.box(-1.5, front - 0.09, 3.7, 5.0, 0.05, 0.5, accent)
    k.box(2.2, front - 0.09, 3.7, 1.2, 0.05, 0.5, awning)
    ribbons(k, w, d, 3.65, 0.3, accent, inset=0.3)
    for side, plane, cs in (
        ("back", d / 2, [-2.0, 2.0]),
        ("left", -w / 2, [-1.5, 1.5]),
        ("right", w / 2, [-1.5, 1.5]),
    ):
        openings(k, side, plane, cs, 0.6, 1.6, 2.0, "graphite", "glass")
    k.box(0, 0, top - 0.4, w + 0.2, d + 0.2, 0.4, "graphite")
    k.box(1.0, 1.0, top, w - 4, d - 4, 0.5, "lime")
    k.blob(-2.0, 1.0, top + 0.7, 0.9, 0.9, 0.7, "lime")
    k.box(w / 2 - 2.5, -1.5, top, 2.0, 1.2, 0.9, "silver", bevel=0.05)
