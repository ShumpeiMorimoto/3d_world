from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_viaduct_deck import build_deck
from your_package.bl.osm_geo_viaduct_wall import build_girder, build_wall
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_types import Viaduct


def build_viaduct(v: Viaduct, buf: MeshBuf, ground: Ground = FLAT) -> None:
    if v.kind == "jr_wall":
        build_wall(v, buf, ground)
    elif v.kind == "jr_girder":
        build_girder(v, buf)
    else:
        build_deck(v, buf, ground)
