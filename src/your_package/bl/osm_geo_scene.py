from dataclasses import dataclass, field

from your_package.bl.osm_geo_buf import ChunkedBuf
from your_package.bl.osm_geo_building import build_building
from your_package.bl.osm_geo_drape import drape
from your_package.bl.osm_geo_roads import build_curb, build_dash, build_road, build_stripe
from your_package.bl.osm_geo_stripes import visible_stripes
from your_package.bl.osm_geo_terrain import build_terrain
from your_package.bl.osm_geo_viaduct import build_viaduct
from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import OsmPlan


@dataclass(slots=True)
class SceneBufs:
    terrain: ChunkedBuf = field(default_factory=ChunkedBuf)
    buildings: ChunkedBuf = field(default_factory=ChunkedBuf)
    roads: ChunkedBuf = field(default_factory=ChunkedBuf)
    viaducts: ChunkedBuf = field(default_factory=ChunkedBuf)


def build_scene_bufs(plan: OsmPlan, ground: Ground) -> SceneBufs:
    out = SceneBufs()
    build_terrain(ground, out.terrain)
    for b in plan.buildings:
        if b.drawn:
            c = b.outline[0]
            build_building(b, out.buildings.at(c[0], c[1]))
    for r in plan.roads:
        build_road(r, out.roads)
    for d in plan.lines:
        build_dash(d, out.roads)
    for d in plan.curbs:
        build_curb(d, out.roads)
    for s in visible_stripes(plan.crossings):
        build_stripe(s, out.roads)
    for buf in out.roads.chunks.values():
        drape(buf, ground)
    for v in plan.viaducts:
        build_viaduct(v, out.viaducts.at(v.points[0][0], v.points[0][1]), ground)
    return out
