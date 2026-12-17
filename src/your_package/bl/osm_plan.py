from dataclasses import replace

from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_buildings import (
    hidden_parts,
    plan_building,
    resolve_heights,
)
from your_package.bl.osm_plan_crossings import plan_crossings
from your_package.bl.osm_plan_curbs import plan_curbs
from your_package.bl.osm_plan_index import PolygonIndex, SegmentIndex
from your_package.bl.osm_plan_lift import lift_attachments
from your_package.bl.osm_plan_lines import plan_lines
from your_package.bl.osm_plan_roads import plan_elevated, plan_roads, split_roads
from your_package.bl.osm_plan_signs import plan_attachments
from your_package.bl.osm_plan_stops import plan_stop_lines
from your_package.bl.osm_plan_street import plan_street_objects
from your_package.bl.osm_plan_types import OsmPlan, Point
from your_package.bl.osm_plan_viaduct import plan_viaducts
from your_package.osm.types import OsmData


def plan_osm(data: OsmData, origin: Point = (0.0, 0.0), terrain: Ground = FLAT) -> OsmPlan:
    polys = PolygonIndex([(b.osm_id, b.outline) for b in data.buildings])
    ground, elevated = split_roads(data.roads)
    roads = plan_roads(ground, polys)
    streets = SegmentIndex()
    cars = SegmentIndex()
    for r in roads:
        streets.add_polyline(r.points, r.width / 2, r.osm_id)
        if r.kind == "car":
            cars.add_polyline(r.points, r.width / 2, r.osm_id)
    highways = {r.osm_id: r.highway for r in ground}
    crossings = plan_crossings(data.crossings, cars, origin, highways)
    lines = plan_lines(roads, crossings, cars) + plan_stop_lines(crossings, cars, highways)
    curbs = plan_curbs(roads, cars)
    heights = resolve_heights(data.buildings)
    hidden = hidden_parts(data.buildings, heights)
    buildings = tuple(
        plan_building(
            b,
            heights[b.osm_id][0],
            heights[b.osm_id][1],
            b.osm_id not in hidden,
            polys,
            streets,
            origin,
            terrain,
        )
        for b in data.buildings
    )
    floors = {b.osm_id: b.floor_z for b in buildings}
    drawn_roads = tuple(r for r in roads if r.highway != "footway")
    signs = tuple(plan_attachments(buildings, drawn_roads, highways, origin))
    viaducts, rail_found = plan_viaducts(data, drawn_roads, polys, terrain)
    rail_objects = tuple(replace(a, fixed=True) for a in rail_found)
    street = plan_street_objects(
        data, drawn_roads, tuple(crossings), buildings, signs + rail_objects, viaducts, origin
    )
    return OsmPlan(
        buildings,
        drawn_roads,
        tuple(lines),
        tuple(crossings),
        tuple(plan_elevated(elevated)),
        tuple(curbs),
        lift_attachments(signs + rail_objects + street, floors, terrain),
        viaducts,
    )
