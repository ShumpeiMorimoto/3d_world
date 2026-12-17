from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._train_def import (
    NOSE_E,
    NOSE_LEN,
    TrainDef,
    crown,
    inset,
    smooth_top,
)
from your_package.bl.coded.prim import Kit


def _slab(
    k: Kit, d: TrainDef, e0: float, e1: float, x0: float, x1: float, up: float, color: str
) -> None:
    half = d.length / 2
    n = 5
    es = [e0 + (e1 - e0) * i / n for i in range(n + 1)]
    upper = [(-half + e, smooth_top(d, e) + up) for e in es]
    lower = [(-half + e, smooth_top(d, e) - 0.1) for e in reversed(es)]
    k.extrude(upper + lower, "yz", x0, x1, color)


def _skin(k: Kit, d: TrainDef, e0: float, e1: float, half_w: float, up: float, color: str) -> None:
    rings, ys = [], []
    for e in [e0, *[x for x in NOSE_E if e0 < x < e1], e1]:
        hw = d.w / 2 - inset(e, 0.2, 0.35)
        pts = [p for p in crown(d, hw, smooth_top(d, e)) if p[0] <= half_w]
        outer = [(x, z + up) for x, z in pts] + [(-x, z + up) for x, z in reversed(pts[:-1])]
        rings.append(outer + [(x, z - 0.07) for x, z in reversed(outer)])
        ys.append(-d.length / 2 + e)
    k.loft(rings, ys, color)


def front(k: Kit, d: TrainDef) -> None:
    y = -d.length / 2
    hw = d.w / 2 - 0.2
    k.extrude(rrect(-hw + 0.1, hw - 0.1, 0.42, 0.88, 0.14), "xz", y - 0.2, y + 0.05, d.skirt)
    k.box(0, y - 0.03, 1.0, 2 * hw - 0.05, 0.05, 0.2, d.body_dark)
    k.box(0, y - 0.012, d.band_z, 2 * hw - 0.02, 0.025, d.band_h, d.band)
    k.box(0, y - 0.03, 1.72, 1.02, 0.05, 0.84, d.body_dark)
    k.box(0, y - 0.05, 1.78, 0.86, 0.04, 0.72, d.door)
    k.box(0, y - 0.07, 1.98, 0.62, 0.03, 0.46, d.glass)
    k.box(0, y - 0.07, 1.8, 0.02, 0.03, 0.14, d.trim)
    for sx in (-1, 1):
        k.box(sx * 1.0, y - 0.035, 1.7, 0.42, 0.06, 0.3, d.body_dark)
        k.box(sx * 1.0, y - 0.07, 1.74, 0.34, 0.03, 0.22, "pearl")
        k.box(sx * 1.0, y - 0.09, 1.79, 0.2, 0.02, 0.12, "lamp_amber")
        k.box(sx * 0.62, y - 0.04, 1.92, 0.16, 0.05, 0.12, "red")
        k.box(sx * 0.62, y - 0.04, 1.74, 0.16, 0.05, 0.12, d.trim)
        k.tube(
            [(sx * 0.55, y - 0.1, 1.2), (sx * 0.55, y - 0.16, 1.4), (sx * 0.55, y - 0.16, 1.6)],
            0.018,
            d.trim,
            seg=6,
        )
    _skin(k, d, 0.12, 0.38, 0.3, 0.014, d.body_dark)
    _skin(k, d, 0.42, NOSE_LEN - 0.08, 0.93, 0.012, d.glass)
    _slab(k, d, 0.4, NOSE_LEN - 0.08, -0.04, 0.04, 0.03, d.body_dark)
