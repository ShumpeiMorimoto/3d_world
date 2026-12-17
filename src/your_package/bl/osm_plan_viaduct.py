from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_types import Attach, RoadPlan, Viaduct
from your_package.bl.osm_plan_viaduct_metro import plan_metro
from your_package.bl.osm_plan_viaduct_rail import plan_jr
from your_package.bl.osm_plan_viaduct_road import plan_footbridges, plan_motorways
from your_package.osm.types import OsmData


def plan_viaducts(
    data: OsmData, roads: tuple[RoadPlan, ...], polys: PolygonIndex, ground: Ground = FLAT
) -> tuple[tuple[Viaduct, ...], tuple[Attach, ...]]:
    jr, jr_objects = plan_jr(data, roads, polys, ground)
    metro, metro_objects = plan_metro(data, polys, ground)
    via = jr + metro + plan_motorways(data, polys, ground) + plan_footbridges(data, polys, ground)
    return tuple(via), tuple(jr_objects + metro_objects)
