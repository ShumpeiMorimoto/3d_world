from your_package.osm.areas import Area
from your_package.osm.elev_field import HeightField
from your_package.osm.elev_measure_anomaly import LIMIT, clusters, context_rows, steep_nodes
from your_package.osm.elev_measure_buildings import landmark_rows, range_distribution
from your_package.osm.elev_measure_rails import rail_rows
from your_package.osm.elev_measure_roads import road_rows
from your_package.osm.elev_poly import resample
from your_package.osm.types import OsmData

TOP_CLUSTERS = 8


def _region_stats(field: HeightField, half: float) -> list[float]:
    n = int(2 * half / field.step) + 1
    return [
        field.at(-half + i * field.step, -half + j * field.step) for j in range(n) for i in range(n)
    ]


def _spread(label: str, vals: list[float]) -> str:
    v = sorted(vals)
    n = len(v)
    q = f"median {v[n // 2]:.2f} p90 {v[int(0.9 * n)]:.2f} max {v[-1]:.2f} m"
    return f"|smooth - raw| {label}: {q}"


def change_rows(raw: HeightField, smooth: HeightField, data: OsmData) -> list[str]:
    half = data.half_m
    nodes = [abs(a - b) for a, b in zip(raw.values, smooth.values, strict=True)]
    road_pts = [
        p
        for r in data.roads
        if not (r.bridge or r.tunnel)
        for p in resample(list(r.points), 5.0)
        if abs(p[0]) <= half and abs(p[1]) <= half
    ]
    on_road = [abs(raw.at(x, y) - smooth.at(x, y)) for x, y in road_pts]
    return [_spread("all nodes", nodes), _spread(f"ground roads ({len(on_road)} pts)", on_road)]


def anomaly_rows(field: HeightField, data: OsmData, label: str) -> list[str]:
    rows = context_rows(field, data, label)
    cl = clusters(field, steep_nodes(field))
    rows.append(f"  clusters: {len(cl)}; largest {TOP_CLUSTERS} (nodes, centre x/y m, peak %)")
    rows += [
        f"    {c.size} nodes at ({c.cx:.0f}, {c.cy:.0f}) peak {100 * c.peak:.0f}%"
        for c in cl[:TOP_CLUSTERS]
    ]
    return rows


def full_report(
    area: Area,
    data: OsmData,
    raw: HeightField,
    smooth: HeightField,
    landmark_names: tuple[str, ...],
) -> str:
    zs = _region_stats(smooth, area.half_m)
    raw_zs = _region_stats(raw, area.half_m)
    out = [
        f"region +-{area.half_m:.0f} m (smooth): min {min(zs):.2f} max {max(zs):.2f} "
        f"range {max(zs) - min(zs):.2f} m; raw min {min(raw_zs):.2f} max {max(raw_zs):.2f}",
        f"origin (scramble crossing): smooth {smooth.at(0, 0):.2f} m, raw {raw.at(0, 0):.2f} m",
        f"limit used for 'steep': {LIMIT * 100:.0f}%",
        "",
        "== named roads (smooth) ==",
        *road_rows(data, smooth, raw),
        "",
        "== landmarks: ground range inside outline (smooth) ==",
        *landmark_rows(data, smooth, landmark_names),
        "== landmarks (raw) ==",
        *landmark_rows(data, raw, landmark_names),
        "",
        "== all buildings: range inside outline ==",
        "smooth: " + range_distribution(data, smooth)[1][0],
        "  " + range_distribution(data, smooth)[1][1],
        "raw: " + range_distribution(data, raw)[1][0],
        "  " + range_distribution(data, raw)[1][1],
        "",
        "== rails (non-tunnel) ==",
        *rail_rows(data, smooth, raw),
        "",
        "== smoothing effect ==",
        *change_rows(raw, smooth, data),
        "",
        "== steep places ==",
        *anomaly_rows(raw, data, "raw"),
        *anomaly_rows(smooth, data, "smooth"),
    ]
    return "\n".join(out)
