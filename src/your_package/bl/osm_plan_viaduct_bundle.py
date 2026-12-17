from bisect import bisect_right
from dataclasses import dataclass
from math import ceil, hypot

from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Point, RoadPlan, Viaduct

MARGIN_M = 3.0
CUT_PAD_M = 1.0
MIN_PIECE_M = 14.0
GIRDER_PAD_M = 4.0
MIN_WALL_M = 6.0


@dataclass(frozen=True, slots=True)
class Bundle:
    """Parallel tracks in a straight frame: s along `u`, l to its left."""

    origin: Point
    u: Point
    tracks: tuple[tuple[Point, ...], ...]
    s0: float
    s1: float
    margin: float = MARGIN_M
    pad: float = CUT_PAD_M

    def world(self, s: float, lat: float) -> Point:
        return (
            self.origin[0] + s * self.u[0] - lat * self.u[1],
            self.origin[1] + s * self.u[1] + lat * self.u[0],
        )

    def local(self, p: Point) -> Point:
        dx, dy = p[0] - self.origin[0], p[1] - self.origin[1]
        return dx * self.u[0] + dy * self.u[1], -dx * self.u[1] + dy * self.u[0]

    def lateral(self, s: float) -> list[float]:
        return sorted(_interp(t, s) for t in self.tracks)

    def lateral_of(self, i: int, s: float) -> float:
        return _interp(self.tracks[i], s)

    def centre_half(self, s: float) -> tuple[float, float]:
        ls = self.lateral(s)
        return (ls[0] + ls[-1]) / 2, (ls[-1] - ls[0]) / 2 + self.margin


def _interp(track: tuple[Point, ...], s: float) -> float:
    i = max(1, min(bisect_right([p[0] for p in track], s), len(track) - 1))
    (s0, l0), (s1, l1) = track[i - 1], track[i]
    return l0 + (l1 - l0) * (s - s0) / (s1 - s0)


def make_bundle(
    chains: list[tuple[Point, ...]], margin: float = MARGIN_M, pad: float = CUT_PAD_M
) -> Bundle | None:
    if not chains:
        return None
    ref = chains[0]
    dx, dy = ref[-1][0] - ref[0][0], ref[-1][1] - ref[0][1]
    for c in chains[1:]:
        ex, ey = c[-1][0] - c[0][0], c[-1][1] - c[0][1]
        sign = 1.0 if ex * dx + ey * dy >= 0 else -1.0
        dx, dy = dx + sign * ex, dy + sign * ey
    d = hypot(dx, dy)
    proto = Bundle(ref[0], (dx / d, dy / d), (), 0.0, 0.0, margin, pad)
    tracks = []
    for c in chains:
        loc = [proto.local(p) for p in c]
        if loc[0][0] > loc[-1][0]:
            loc.reverse()
        if all(b[0] > a[0] + 1e-6 for a, b in zip(loc, loc[1:], strict=False)):
            tracks.append(tuple(loc))
    if not tracks:
        return None
    s0 = max(t[0][0] for t in tracks)
    s1 = min(t[-1][0] for t in tracks)
    if s1 - s0 < MIN_PIECE_M:
        return None
    return Bundle(proto.origin, proto.u, tuple(tracks), s0, s1, margin, pad)


def kept_intervals(b: Bundle, polys: PolygonIndex) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    start: float | None = None
    n = max(1, ceil(b.s1 - b.s0))
    for k in range(n + 1):
        s = b.s0 + (b.s1 - b.s0) * k / n
        c, h = b.centre_half(s)
        probes = [b.world(s, c + f * (h + b.pad)) for f in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        free = all(polys.containing(p) is None for p in probes)
        if free and start is None:
            start = s
        elif not free and start is not None:
            out.append((start, b.s0 + (b.s1 - b.s0) * (k - 1) / n))
            start = None
    if start is not None:
        out.append((start, b.s1))
    return [r for r in out if r[1] - r[0] >= MIN_PIECE_M]


def girder_spans(b: Bundle, roads: tuple[RoadPlan, ...]) -> list[tuple[float, float]]:
    """s intervals where a car road passes through the bundle's band, padded."""
    spans: list[tuple[float, float]] = []
    for r in roads:
        if r.kind != "car":
            continue
        hit: list[float] = []
        for a, c in zip(r.points, r.points[1:], strict=False):
            n = max(1, ceil(hypot(c[0] - a[0], c[1] - a[1]) / 1.5))
            for k in range(n + 1):
                p = (a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n)
                s, lat = b.local(p)
                if b.s0 <= s <= b.s1:
                    cen, half = b.centre_half(s)
                    if abs(lat - cen) <= half + r.width / 2:
                        hit.append(s)
        if hit:
            pad = GIRDER_PAD_M + r.width * 0.75
            spans.append((min(hit) - pad, max(hit) + pad))
    spans.sort()
    merged: list[tuple[float, float]] = []
    for lo, hi in spans:
        if merged and lo <= merged[-1][1] + 8.0:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def piece(
    b: Bundle, kind: str, lo: float, hi: float, z: float, step: float, caps: tuple[bool, bool]
) -> Viaduct:
    n = max(1, ceil((hi - lo) / step))
    ss = [lo + (hi - lo) * k / n for k in range(n + 1)]
    cen = [b.centre_half(s) for s in ss]
    pts = tuple(b.world(s, c) for s, (c, _) in zip(ss, cen, strict=True))
    halves = tuple(h for _, h in cen)
    tracks = tuple(tuple(b.world(*p) for p in clipped_track(t, lo, hi)) for t in b.tracks)
    return Viaduct(kind, pts, max(halves) * 2, z, halves=halves, tracks=tracks, caps=caps)


def clipped_track(t: tuple[Point, ...], lo: float, hi: float) -> list[Point]:
    mid = [p for p in t if lo < p[0] < hi]
    return [(lo, _interp(t, lo)), *mid, (hi, _interp(t, hi))]


def layout(
    kept: list[tuple[float, float]], girders: list[tuple[float, float]], split_m: float
) -> list[tuple[str, float, float, tuple[bool, bool]]]:
    """(kind, lo, hi, caps) pieces: walls cut to at most split_m, girders where roads cross."""
    out: list[tuple[str, float, float, tuple[bool, bool]]] = []
    for lo, hi in kept:
        segs: list[tuple[str, float, float]] = []
        cur = lo
        for g0, g1 in sorted(
            (max(g0, lo), min(g1, hi)) for g0, g1 in girders if g1 > lo and g0 < hi
        ):
            g0 = max(g0, cur)
            if g0 - cur < MIN_WALL_M:
                g0 = cur
            if g0 > cur:
                segs.append(("wall", cur, g0))
            segs.append(("girder", g0, g1))
            cur = g1
        if segs and hi - cur < MIN_WALL_M:
            segs[-1] = ("girder", segs[-1][1], hi)
        elif hi > cur:
            segs.append(("wall", cur, hi))
        for kind, a, c in segs:
            if kind == "girder":
                out.append((kind, a, c, (a <= lo + 1e-6, c >= hi - 1e-6)))
                continue
            n = max(1, ceil((c - a) / split_m))
            for k in range(n):
                out.append(
                    (kind, a + (c - a) * k / n, a + (c - a) * (k + 1) / n, (k == 0, k == n - 1))
                )
    return out
