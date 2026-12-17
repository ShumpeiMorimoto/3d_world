from your_package.bl.osm_plan_arch import plan_arch
from your_package.bl.osm_plan_cars import plan_cars
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_lamps import plan_lamps
from your_package.bl.osm_plan_lanes import build_ctx
from your_package.bl.osm_plan_plaza import plan_plaza
from your_package.bl.osm_plan_rails import plan_rails
from your_package.bl.osm_plan_sidewalk_props import plan_sidewalk_props
from your_package.bl.osm_plan_signals import plan_signals
from your_package.bl.osm_plan_street_stats import RAIL_MAX, TREE_TOTAL
from your_package.bl.osm_plan_trees import plan_edge_trees, plan_osm_trees
from your_package.bl.osm_plan_types import (
    Attach,
    BuildingPlan,
    CrossingPlan,
    Point,
    RoadPlan,
    Viaduct,
)
from your_package.osm.types import OsmData


def plan_street_objects(
    data: OsmData,
    roads: tuple[RoadPlan, ...],
    crossings: tuple[CrossingPlan, ...],
    buildings: tuple[BuildingPlan, ...],
    taken: tuple[Attach, ...],
    viaducts: tuple[Viaduct, ...],
    origin: Point,
) -> tuple[Attach, ...]:
    polys = PolygonIndex([(b.osm_id, b.outline) for b in buildings if b.drawn])
    oneway = {r.osm_id: r.oneway for r in data.roads}
    nodes = [c.points[0] for c in data.crossings if c.kind == "traffic_signals" and c.points]
    ctx = build_ctx(roads, crossings, polys, oneway, origin, taken, nodes)
    plan_plaza(ctx, data.pois)
    plan_arch(ctx, {r.osm_id: r.name for r in data.roads})
    plan_signals(ctx)
    plan_lamps(ctx, data.pois)
    osm_trees = plan_osm_trees(ctx, data.pois)
    plan_cars(ctx)
    plan_sidewalk_props(ctx, buildings, data.pois)
    plan_rails(ctx, RAIL_MAX)
    plan_edge_trees(ctx, max(0, TREE_TOTAL - osm_trees))
    return tuple(ctx.out)
