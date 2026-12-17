from dataclasses import dataclass

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import strut
from your_package.bl.coded.shibuya._vehicle import wheels


@dataclass(frozen=True)
class TrainStyle:
    w: float
    length: float
    body: str
    roof: str
    glass: str
    door: str
    under: str
    band: str
    gear: str
    doors: tuple[float, ...]
    z0: float = 0.95
    top: float = 3.4
    win_z: float = 1.75
    win_h: float = 1.15
    band_z: float = 1.2
    band_h: float = 0.3
    roof_h: float = 0.3
    roof_taper: float = 0.7
    door_w: float = 1.3


def windows(s: TrainStyle) -> list[tuple[float, float]]:
    half = s.length / 2
    edges = [-half + 0.5]
    for d in s.doors:
        edges += [d - s.door_w / 2 - 0.1, d + s.door_w / 2 + 0.1]
    edges.append(half - 0.5)
    out: list[tuple[float, float]] = []
    for a, b in zip(edges[::2], edges[1::2], strict=True):
        n = max(1, round((b - a) / 1.7))
        step = (b - a) / n
        out += [(a + step * (i + 0.5), step - 0.28) for i in range(n)]
    return out


def side_detail(k: Kit, s: TrainStyle, y0: float) -> None:
    for sx in (-1, 1):
        x = sx * (s.w / 2 + 0.02)
        for yc, ww in windows(s):
            if yc - ww / 2 >= y0:
                k.box(x, yc, s.win_z, 0.05, ww, s.win_h, s.glass)
        k.box(
            sx * (s.w / 2 + 0.015),
            (y0 + s.length / 2) / 2,
            s.band_z,
            0.04,
            s.length / 2 - y0,
            s.band_h,
            s.band,
        )
        for d in s.doors:
            k.box(sx * (s.w / 2 + 0.03), d, s.z0, 0.06, s.door_w, s.top - s.z0 - 0.1, s.door)
            k.box(
                sx * (s.w / 2 + 0.06),
                d,
                s.win_z - 0.05,
                0.03,
                s.door_w - 0.4,
                s.win_h + 0.1,
                s.glass,
            )


def underframe(k: Kit, s: TrainStyle) -> None:
    half = s.length / 2
    k.box(0, 0, s.z0 - 0.25, s.w - 0.3, s.length - 0.4, 0.3, s.under)
    k.box(0, 0, 0.5, 2.1, s.length - 5.0, 0.5, s.under)
    for y in (-(half - 3.0), half - 3.0):
        k.box(0, y, 0.3, 2.0, 2.4, 0.5, s.under)
        wheels(k, 1.9, (y - 0.9, y + 0.9), 0.43, 0.14, s.gear, "")


def car_body(k: Kit, s: TrainStyle, y0: float | None = None) -> None:
    """Body from y0 (default the -Y end) to the +Y end, flat gangway at the +Y end."""
    start = -s.length / 2 if y0 is None else y0
    length = s.length / 2 - start
    mid = (start + s.length / 2) / 2
    k.box(0, mid, s.z0, s.w, length, s.top - s.z0, s.body)
    k.box(0, mid, s.top, s.w - 0.1, length, s.roof_h, s.roof, top=(s.w * s.roof_taper, length))
    k.box(0, s.length / 2 + 0.03, s.z0 + 0.1, 1.2, 0.06, 2.2, s.under)


def roof_gear(k: Kit, s: TrainStyle, units: tuple[float, ...], pantograph: float | None) -> None:
    z = s.top + s.roof_h
    for y in units:
        k.box(0, y, z, 1.4, 4.0, 0.28, s.door)
    if pantograph is not None:
        k.box(0, pantograph, z, 1.8, 1.8, 0.1, s.under)
        k.box(0, pantograph, z + 0.26, 1.9, 0.14, 0.05, s.under)
        strut(
            k, "yz", -0.6, -0.5, (pantograph - 0.8, z + 0.1), (pantograph, z + 0.28), 0.06, s.under
        )
        strut(k, "yz", 0.5, 0.6, (pantograph - 0.8, z + 0.1), (pantograph, z + 0.28), 0.06, s.under)
