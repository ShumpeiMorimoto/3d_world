from pathlib import Path

import bpy

from your_package.bl.kit_library import CACHE_ROOT
from your_package.bl.osm_bl_attach import place_attachments
from your_package.bl.osm_bl_mesh import chunks_to_objects, colormap_material
from your_package.bl.osm_bl_trim import trim_chunks_to_objects, trim_material
from your_package.bl.osm_geo_scene import build_scene_bufs
from your_package.bl.osm_ground import FLAT
from your_package.bl.osm_ground_load import load_ground
from your_package.bl.osm_load import load_osm
from your_package.bl.osm_plan import plan_osm
from your_package.bl.trim_sheet import write_sheet

TRIM_SHEET = CACHE_ROOT / "trim" / "sheet.png"


def build_osm_scene(area_name: str, colormap: Path, terrain: bool = False) -> dict[str, int]:
    data = load_osm(area_name)
    ground = load_ground(area_name, data) if terrain else FLAT
    plan = plan_osm(data, terrain=ground)
    bufs = build_scene_bufs(plan, ground)
    coll = bpy.data.collections.new("Osm")
    bpy.context.scene.collection.children.link(coll)
    mat = colormap_material(colormap)
    tris_g = chunks_to_objects("Ground", bufs.terrain, mat, coll, "-col")
    tris_b = chunks_to_objects("Bld", bufs.buildings, mat, coll)
    trim_mat = trim_material(write_sheet(TRIM_SHEET))
    trim_chunks_to_objects("BldTrim", bufs.buildings, trim_mat, coll, colormap)
    tris_r = chunks_to_objects("Road", bufs.roads, mat, coll)
    tris_v = chunks_to_objects("Via", bufs.viaducts, mat, coll)
    tris_a = place_attachments(plan.attachments, coll, colormap)
    print(f"[osm] attachments={len(plan.attachments)} tris_attachments={tris_a}")
    print(
        f"[osm] buildings={len(plan.buildings)} tris_buildings={tris_b} roads={len(plan.roads)} "
        f"lines={len(plan.lines)} crossings={len(plan.crossings)} tris_roads={tris_r} "
        f"elevated={len(plan.elevated)}"
    )
    return {
        "tris_ground": tris_g,
        "tris_buildings": tris_b,
        "tris_roads": tris_r,
        "tris_viaducts": tris_v,
        "tris_attachments": tris_a,
    }
