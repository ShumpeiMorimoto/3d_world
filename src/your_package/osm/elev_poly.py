from math import hypot

Point = tuple[float, float]


def length(points: list[Point]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:], strict=False))


def resample(points: list[Point], step: float) -> list[Point]:
    """Points every `step` metres along the polyline, including both ends."""
    if len(points) < 2:
        return list(points)
    total = length(points)
    n = max(1, round(total / step))
    out: list[Point] = []
    seg = 0
    walked = 0.0
    for k in range(n + 1):
        target = total * k / n
        while seg < len(points) - 2:
            a, b = points[seg], points[seg + 1]
            seg_len = hypot(b[0] - a[0], b[1] - a[1])
            if walked + seg_len >= target:
                break
            walked += seg_len
            seg += 1
        a, b = points[seg], points[seg + 1]
        seg_len = hypot(b[0] - a[0], b[1] - a[1])
        t = 0.0 if seg_len < 1e-9 else min(max((target - walked) / seg_len, 0.0), 1.0)
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def inside(point: Point, ring: tuple[Point, ...]) -> bool:
    x, y = point
    hit = False
    for i, (x0, y0) in enumerate(ring):
        x1, y1 = ring[(i + 1) % len(ring)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0):
            hit = not hit
    return hit


def clip_to_square(points: list[Point], half: float) -> list[Point]:
    return [p for p in points if abs(p[0]) <= half and abs(p[1]) <= half]


def chain(ways: list[list[Point]], tol: float = 3.0) -> list[Point]:
    """Greedy chain from the longest way; ways meeting an end within tol are appended."""
    pool = sorted((list(w) for w in ways if len(w) >= 2), key=length, reverse=True)
    if not pool:
        return []
    cur = pool.pop(0)
    grew = True
    while grew:
        grew = False
        for i, w in enumerate(pool):
            for cand in (w, w[::-1]):
                if hypot(cand[0][0] - cur[-1][0], cand[0][1] - cur[-1][1]) <= tol:
                    cur = cur + cand
                elif hypot(cand[-1][0] - cur[0][0], cand[-1][1] - cur[0][1]) <= tol:
                    cur = cand + cur
                else:
                    continue
                pool.pop(i)
                grew = True
                break
            if grew:
                break
    return cur
