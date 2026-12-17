from math import hypot

Point = tuple[float, float]


def signed_area(pts: list[Point] | tuple[Point, ...]) -> float:
    s = 0.0
    for i, (x0, y0) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        s += x0 * y1 - x1 * y0
    return s / 2.0


def centroid(pts: tuple[Point, ...]) -> Point:
    a = signed_area(pts)
    if abs(a) < 1e-9:
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    cx = cy = 0.0
    for i, (x0, y0) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        c = x0 * y1 - x1 * y0
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    return (cx / (6.0 * a), cy / (6.0 * a))


def normalize_ring(pts: list[Point]) -> tuple[Point, ...] | None:
    """Drop the closing duplicate and orient counter-clockwise; None if degenerate."""
    ring = list(pts)
    if len(ring) > 1 and hypot(ring[0][0] - ring[-1][0], ring[0][1] - ring[-1][1]) < 1e-6:
        ring.pop()
    if len(ring) < 3 or abs(signed_area(ring)) < 1e-6:
        return None
    if signed_area(ring) < 0:
        ring.reverse()
    return tuple(ring)


def outside_square(pts: tuple[Point, ...], half_m: float) -> bool:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return max(xs) < -half_m or min(xs) > half_m or max(ys) < -half_m or min(ys) > half_m


def join_rings(segments: list[list[Point]]) -> list[list[Point]]:
    """Chain open way segments into closed rings by shared endpoints."""
    rings: list[list[Point]] = []
    pool = [list(s) for s in segments if len(s) >= 2]
    while pool:
        cur = pool.pop(0)
        while cur[0] != cur[-1]:
            for i, seg in enumerate(pool):
                if seg[0] == cur[-1]:
                    cur += seg[1:]
                elif seg[-1] == cur[-1]:
                    cur += seg[::-1][1:]
                elif seg[-1] == cur[0]:
                    cur = seg + cur[1:]
                elif seg[0] == cur[0]:
                    cur = seg[::-1] + cur[1:]
                else:
                    continue
                pool.pop(i)
                break
            else:
                break
        if cur[0] == cur[-1]:
            rings.append(cur)
    return rings
