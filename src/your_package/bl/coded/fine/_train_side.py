from your_package.bl.coded.fine._train_def import WALL0, TrainDef
from your_package.bl.coded.fine._train_stud import stud
from your_package.bl.coded.prim import Kit


def bays(d: TrainDef, lo: float) -> list[tuple[float, float]]:
    hi = d.length / 2 - 0.55
    edges = [lo]
    for y in d.doors:
        edges += [y - d.door_w / 2 - 0.12, y + d.door_w / 2 + 0.12]
    edges.append(hi)
    out: list[tuple[float, float]] = []
    for a, b in zip(edges[::2], edges[1::2], strict=True):
        n = max(1, round((b - a) / 1.55))
        step = (b - a) / n
        out += [(a + step * (i + 0.5), step - 0.22) for i in range(n)]
    return out


def band(k: Kit, d: TrainDef, y0: float, y1: float) -> None:
    mid, span = (y0 + y1) / 2, y1 - y0
    for sx in (-1, 1):
        x = sx * (d.w / 2 + 0.006)
        if not d.lofted_band:
            k.box(x, mid, d.band_z, 0.012, span, d.band_h, d.band)
        k.box(x, mid, d.win_z + d.win_h + 0.14, 0.012, span, 0.05, d.trim)


def gutter(k: Kit, d: TrainDef, y0: float, y1: float) -> None:
    for sx in (-1, 1):
        x, z = sx * (d.w / 2 + 0.005), d.sh + 0.04
        k.tube([(x, y0, z), (x, y1, z)], 0.022, d.trim, seg=6)


def rivets(k: Kit, d: TrainDef, y0: float, y1: float) -> None:
    n = int((y1 - y0) / 0.5)
    for z in (d.band_z + d.band_h + 0.07, d.band_z - 0.07):
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            if any(abs(y - dy) < d.door_w / 2 + 0.2 for dy in d.doors):
                continue
            for sx in (-1, 1):
                stud(k, sx * (d.w / 2 + 0.012), y, z, d.trim)


def window(k: Kit, d: TrainDef, sx: int, yc: float, ww: float) -> None:
    x = sx * d.w / 2
    k.box(x + sx * 0.012, yc, d.win_z, 0.024, ww, d.win_h, d.glass)
    k.box(x + sx * 0.02, yc, d.win_z + d.win_h * 0.52, 0.026, ww + 0.06, 0.035, d.trim)
    k.box(x + sx * 0.02, yc + ww * 0.3, d.win_z + d.win_h - 0.14, 0.03, 0.06, 0.1, d.trim)


def door(k: Kit, d: TrainDef, sx: int, yc: float) -> None:
    x = sx * d.w / 2
    dw = d.door_w
    z0 = d.z0 + WALL0
    h = d.sh - 0.1 - z0
    leaf = dw / 2 - 0.015
    for i in (-1, 1):
        yl = yc + i * (leaf / 2 + 0.015)
        k.box(x + sx * 0.015, yl, z0, 0.03, leaf, h, d.door)
        k.box(x + sx * 0.032, yl, z0 + 0.55, 0.02, leaf * 0.62, h - 0.75, d.glass)
        k.box(x + sx * 0.032, yl, z0 + 0.1, 0.02, leaf * 0.7, 0.25, d.trim)
    k.box(x + sx * 0.025, yc, z0, 0.04, 0.03, h, d.body_dark)


def side_details(k: Kit, d: TrainDef, cab: bool) -> None:
    half = d.length / 2
    lo = d.cab_window[1] + 0.1 if cab else -half + 0.55
    start = d.cab_window[0] if cab else -half + 0.12
    band(k, d, start, half - 0.12)
    gutter(k, d, start + (1.3 if cab else 0.25), half - 0.4)
    rivets(k, d, lo if cab else start + 0.2, half - 0.35)
    wins = bays(d, lo)
    for sx in (-1, 1):
        for yc, ww in wins:
            window(k, d, sx, yc, ww)
        for y in d.doors:
            door(k, d, sx, y)
        if cab:
            a, b = d.cab_window
            window(k, d, sx, (a + b) / 2, b - a - 0.12)
