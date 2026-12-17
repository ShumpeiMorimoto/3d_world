from typing import Any

from your_package.osm.areas import Area
from your_package.osm.geometry import (
    centroid,
    join_rings,
    normalize_ring,
    outside_square,
    signed_area,
)
from your_package.osm.project import Point, Projector
from your_package.osm.tags import (
    PEDESTRIAN_HIGHWAYS,
    building_height,
    is_flag,
    layer_of,
    name_of,
    poi_kind,
    road_width,
)
from your_package.osm.types import Building, Crossing, OsmData, Poi, Rail, Road

Json = dict[str, Any]


def _line(geometry: Any, proj: Projector) -> list[Point]:
    if not isinstance(geometry, list):
        return []
    return [proj.to_local(g["lat"], g["lon"]) for g in geometry if "lat" in g and "lon" in g]


def _tags(el: Json) -> dict[str, str]:
    raw = el.get("tags")
    return {str(k): str(v) for k, v in raw.items()} if isinstance(raw, dict) else {}


def _buildings(el: Json, tags: dict[str, str], proj: Projector, half_m: float) -> list[Building]:
    is_part = "building" not in tags
    kind = tags.get("building") or tags.get("building:part") or "yes"
    if el.get("type") == "relation":
        segs = [
            _line(m.get("geometry"), proj)
            for m in el.get("members", [])
            if m.get("type") == "way" and m.get("role") == "outer"
        ]
        rings = join_rings(segs)
    else:
        rings = [_line(el.get("geometry"), proj)]
    height, levels = building_height(tags)
    out: list[Building] = []
    for raw in rings:
        ring = normalize_ring(raw)
        if ring is None or outside_square(ring, half_m):
            continue
        area = abs(signed_area(ring))
        out.append(
            Building(
                int(el["id"]),
                ring,
                height,
                levels,
                name_of(tags),
                kind,
                area,
                centroid(ring),
                is_part,
            )
        )
    return out


def parse_osm(raw: Json, area: Area) -> OsmData:
    proj = Projector(area)
    half = area.half_m
    buildings: list[Building] = []
    roads: list[Road] = []
    rails: list[Rail] = []
    crossings: list[Crossing] = []
    pois: list[Poi] = []
    for el in raw.get("elements", []):
        tags = _tags(el)
        kind = el.get("type")
        eid = int(el.get("id", 0))
        if kind == "node":
            if tags.get("highway") in ("crossing", "traffic_signals") and "lat" in el:
                p = proj.to_local(el["lat"], el["lon"])
                if not outside_square((p,), half):
                    crossings.append(Crossing(eid, tags["highway"], (p,)))
            elif (pk := poi_kind(tags)) is not None and "lat" in el:
                p = proj.to_local(el["lat"], el["lon"])
                if not outside_square((p,), half):
                    pois.append(Poi(eid, pk, p, name_of(tags)))
            continue
        if "building" in tags or "building:part" in tags:
            buildings += _buildings(el, tags, proj, half)
            continue
        if kind != "way":
            continue
        pts = tuple(_line(el.get("geometry"), proj))
        if len(pts) < 2 or outside_square(pts, half):
            continue
        highway = tags.get("highway")
        if tags.get("footway") == "crossing" or highway == "crossing":
            crossings.append(Crossing(eid, "footway_crossing", pts))
        elif highway:
            roads.append(
                Road(
                    eid,
                    pts,
                    highway,
                    road_width(tags),
                    is_flag(tags.get("bridge")),
                    is_flag(tags.get("tunnel")),
                    layer_of(tags),
                    name_of(tags),
                    tags.get("oneway") in ("yes", "-1", "true", "1"),
                    highway in PEDESTRIAN_HIGHWAYS,
                )
            )
        elif "railway" in tags:
            rails.append(
                Rail(
                    eid,
                    pts,
                    tags["railway"],
                    is_flag(tags.get("bridge")),
                    is_flag(tags.get("tunnel")),
                    layer_of(tags),
                    name_of(tags),
                )
            )
    return OsmData(
        half, tuple(buildings), tuple(roads), tuple(rails), tuple(crossings), tuple(pois)
    )
