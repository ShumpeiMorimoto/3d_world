from collections import defaultdict
from math import hypot

from your_package.osm.types import Building, OsmData

TOP_N = 15


def polyline_length(points: tuple[tuple[float, float], ...]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:], strict=False))


def _building_line(b: Building) -> str:
    h = "-" if b.height_m is None else f"{b.height_m:.1f}"
    return (
        f"  {b.name}  h={h}m  area={b.area_m2:.0f}m2  "
        f"c=({b.centroid[0]:.0f}, {b.centroid[1]:.0f})  id={b.osm_id}"
    )


def summarize(data: OsmData) -> str:
    whole = [b for b in data.buildings if not b.is_part]
    parts = [b for b in data.buildings if b.is_part]
    with_h = [b for b in whole if b.height_m is not None]
    named = [b for b in whole if b.name]
    lines = [f"buildings: {len(whole)} (building:part {len(parts)})"]
    pct = 100.0 * len(with_h) / len(whole) if whole else 0.0
    lines.append(f"with height: {len(with_h)} ({pct:.1f}%), named: {len(named)}")
    lines.append(f"top {TOP_N} named by area:")
    lines += [_building_line(b) for b in sorted(named, key=lambda b: -b.area_m2)[:TOP_N]]
    tall = [b for b in named if b.height_m is not None]
    lines.append(f"top {TOP_N} named by height:")
    lines += [_building_line(b) for b in sorted(tall, key=lambda b: -(b.height_m or 0))[:TOP_N]]

    count: dict[str, int] = defaultdict(int)
    length: dict[str, float] = defaultdict(float)
    for r in data.roads:
        count[r.highway] += 1
        length[r.highway] += polyline_length(r.points)
    lines.append(f"roads: {len(data.roads)}")
    for k in sorted(count, key=lambda k: -length[k]):
        lines.append(f"  {k}: {count[k]} ways, {length[k]:.0f} m")
    lines.append(f"  bridge ways: {sum(r.bridge for r in data.roads)}")

    rcount: dict[str, int] = defaultdict(int)
    for rl in data.rails:
        rcount[rl.railway] += 1
    elevated = sum(rl.bridge for rl in data.rails)
    lines.append(f"rails: {len(data.rails)}, elevated(bridge): {elevated}")
    lines.append("  " + ", ".join(f"{k}={v}" for k, v in sorted(rcount.items())))
    ckinds: dict[str, int] = defaultdict(int)
    for c in data.crossings:
        ckinds[c.kind] += 1
    lines.append(f"crossings: {len(data.crossings)}")
    lines.append("  " + ", ".join(f"{k}={v}" for k, v in sorted(ckinds.items())))
    return "\n".join(lines)
