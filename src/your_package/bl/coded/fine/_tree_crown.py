import math
import random
from dataclasses import dataclass

from your_package.bl.coded.prim import Kit

Vec = tuple[float, float, float]
TIER = ("foliage_lt", "foliage", "foliage_dk")


@dataclass(frozen=True)
class Lump:
    at: Vec
    r: float
    flat: float = 0.78
    parts: int = 14
    spread: float = 0.85


@dataclass(frozen=True)
class TreeDef:
    seed: int
    trunk: list[Vec]
    trunk_r: list[float]
    lumps: list[Lump]
    flare: float = 0.42
    sink: float = 0.3


def lerp(a: Vec, b: Vec, t: float) -> Vec:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _icosa() -> list[Vec]:
    g = (1 + 5**0.5) / 2
    base = [(sx, sy * g, 0.0) for sx in (-1, 1) for sy in (-1, 1)]
    pts = base + [(z, x, y) for x, y, z in base] + [(y, z, x) for x, y, z in base]
    return [(x, y, z) for x, y, z in pts]


ICOSA = _icosa()


def _unit(v: Vec) -> Vec:
    n = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return (v[0] / n, v[1] / n, v[2] / n)


UNIT = [_unit(p) for p in ICOSA]


def rough_points(rng: random.Random, rx: float, ry: float, rz: float, jit: float) -> list[Vec]:
    return [
        (
            u[0] * rx * (1 + jit * (rng.random() * 2 - 1)),
            u[1] * ry * (1 + jit * (rng.random() * 2 - 1)),
            u[2] * rz * (1 + jit * (rng.random() * 2 - 1)),
        )
        for u in UNIT
    ]


def lump(k: Kit, rng: random.Random, lp: Lump) -> None:
    cx, cy, cz = lp.at
    for i in range(lp.parts):
        core = i == 0
        if core:
            off, rr = (0.0, 0.0, 0.0), lp.r * 0.72
        else:
            a = rng.random() * math.tau + i
            d = lp.r * lp.spread * (0.6 + 0.5 * rng.random())
            off = (math.cos(a) * d, math.sin(a) * d, lp.r * 0.3 * (rng.random() - 0.35))
            rr = lp.r * (0.3 + 0.14 * rng.random())
        jit = 0.12 if core else 0.27
        pts = rough_points(rng, rr, rr * (0.85 + 0.25 * rng.random()), rr * lp.flat, jit)
        k.hull(
            pts,
            *TIER,
            at=(cx + off[0], cy + off[1], cz + off[2]),
            rz=rng.random() * math.pi,
            split=(0.5, 0.0),
        )


def build_tree(k: Kit, d: TreeDef) -> None:
    rng = random.Random(d.seed)
    f = d.flare
    k.lathe(
        [(0, 0), (f, 0), (f * 0.8, 0.1), (f * 0.64, 0.24), (f * 0.52, 0.42), (0, 0.42)],
        "bark",
        seg=8,
    )
    k.tube(d.trunk, d.trunk_r, "bark", seg=8, curve=2)
    top = d.trunk[-1]
    for i, lp in enumerate(d.lumps):
        end = (lp.at[0], lp.at[1], lp.at[2] - lp.r * d.sink)
        mid = lerp(top, end, 0.5)
        sx = (end[1] - top[1]) * 0.12 * (1 if i % 2 else -1)
        sy = -(end[0] - top[0]) * 0.12 * (1 if i % 2 else -1)
        bend = (mid[0] + sx, mid[1] + sy, mid[2] + 0.25)
        r0 = d.trunk_r[-1] * 0.9
        k.tube([top, bend, end], [r0, r0 * 0.7, r0 * 0.4], "bark", seg=6, curve=1)
    for lp in d.lumps:
        lump(k, rng, lp)
