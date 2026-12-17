from your_package.osm.elev_field import HeightField
from your_package.osm.elev_poly import Point, chain, clip_to_square, length
from your_package.osm.elev_profile import profile
from your_package.osm.types import OsmData

SLOPE_ROADS: tuple[tuple[str, frozenset[str]], ...] = (
    ("道玄坂", frozenset({"道玄坂"})),
    ("宮益坂", frozenset({"宮益坂"})),
    ("公園通り", frozenset({"公園通り", "公園通り(勤労福祉会館前)"})),
    ("スペイン坂", frozenset({"スペイン坂"})),
    ("井ノ頭通り", frozenset({"井ノ頭通り"})),
    ("文化村通り", frozenset({"文化村通り"})),
    ("オルガン坂", frozenset({"オルガン坂", "オルガン坂(勤労福祉会館前)"})),
    ("渋谷さくら坂", frozenset({"渋谷さくら坂"})),
    ("青山通り(金王坂)", frozenset({"青山通り(金王坂)"})),
    ("青山通り", frozenset({"青山通り"})),
    ("玉川通り", frozenset({"玉川通り"})),
    ("明治通り", frozenset({"明治通り"})),
    ("神宮通り", frozenset({"神宮通り"})),
    ("渋谷中央通り", frozenset({"渋谷中央通り"})),
    ("宇田川通り", frozenset({"宇田川通り"})),
    ("六本木通り", frozenset({"六本木通り"})),
)


def road_rows(data: OsmData, smooth: HeightField, raw: HeightField) -> list[str]:
    rows = [
        "name | ways | chain/total m | low end z -> high end z | dz | mean % | max10m % (raw max)"
    ]
    for label, names in SLOPE_ROADS:
        ways: list[list[Point]] = []
        for r in data.roads:
            if r.name in names and not r.bridge and not r.tunnel:
                clipped = clip_to_square(list(r.points), data.half_m)
                if len(clipped) >= 2:
                    ways.append(clipped)
        if not ways:
            rows.append(f"{label} | 0 | not in data")
            continue
        line = chain(ways)
        if smooth.at(*line[0]) > smooth.at(*line[-1]):
            line = line[::-1]
        ps = profile(line, smooth)
        pr = profile(line, raw)
        total = sum(length(w) for w in ways)
        rows.append(
            f"{label} | {len(ways)} | {ps.length_m:.0f}/{total:.0f} | "
            f"{ps.z_start:.1f} -> {ps.z_end:.1f} | {ps.z_end - ps.z_start:+.1f} | "
            f"{100 * ps.mean_slope:.1f} | {100 * ps.max_slope:.1f} ({100 * pr.max_slope:.1f})"
        )
    return rows
