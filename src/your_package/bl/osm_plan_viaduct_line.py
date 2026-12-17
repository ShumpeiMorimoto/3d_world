from collections.abc import Callable
from math import ceil, hypot

from your_package.bl.osm_plan_types import Point


def chain_ways(ways: list[tuple[Point, ...]]) -> list[tuple[Point, ...]]:
    ends: dict[Point, list[int]] = {}
    for i, w in enumerate(ways):
        for e in (w[0], w[-1]):
            ends.setdefault(e, []).append(i)
    used: set[int] = set()
    out: list[tuple[Point, ...]] = []
    for i, first in enumerate(ways):
        if i in used:
            continue
        used.add(i)
        pts = list(first)
        for _ in range(2):
            while True:
                tail = pts[-1]
                cand = [j for j in ends[tail] if j not in used]
                if len(ends[tail]) != 2 or len(cand) != 1:
                    break
                used.add(cand[0])
                w = list(ways[cand[0]])
                if w[0] != tail:
                    w.reverse()
                pts.extend(w[1:])
            pts.reverse()
        out.append(tuple(pts))
    return out


def arc_length(pts: tuple[Point, ...] | list[Point]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:], strict=False))


def point_at(pts: tuple[Point, ...], s: float) -> tuple[Point, Point]:
    """Position and unit tangent at arc length s (clamped)."""
    acc = 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        seg = hypot(b[0] - a[0], b[1] - a[1])
        if seg > 1e-9 and (acc + seg >= s or b is pts[-1]):
            t = max(0.0, min(1.0, (s - acc) / seg))
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (
                (b[0] - a[0]) / seg,
                (b[1] - a[1]) / seg,
            )
        acc += seg
    return pts[-1], (1.0, 0.0)


def slice_arc(pts: tuple[Point, ...], s0: float, s1: float) -> tuple[Point, ...]:
    out = [point_at(pts, s0)[0]]
    acc = 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        acc += hypot(b[0] - a[0], b[1] - a[1])
        if s0 + 1e-6 < acc < s1 - 1e-6:
            out.append(b)
    out.append(point_at(pts, s1)[0])
    return tuple(out)


def resample(pts: tuple[Point, ...], step: float) -> tuple[Point, ...]:
    length = arc_length(pts)
    n = max(1, ceil(length / step))
    return tuple(point_at(pts, length * k / n)[0] for k in range(n + 1))


def runs(
    pts: tuple[Point, ...], keep: Callable[[Point], bool], step: float = 1.0
) -> list[tuple[float, float]]:
    """Arc intervals of pts where keep(point) holds, sampled every `step` metres."""
    length = arc_length(pts)
    n = max(1, ceil(length / step))
    out: list[tuple[float, float]] = []
    start: float | None = None
    for k in range(n + 1):
        s = length * k / n
        if keep(point_at(pts, s)[0]):
            if start is None:
                start = s
        elif start is not None:
            out.append((start, length * (k - 1) / n))
            start = None
    if start is not None:
        out.append((start, length))
    return [r for r in out if r[1] > r[0]]
