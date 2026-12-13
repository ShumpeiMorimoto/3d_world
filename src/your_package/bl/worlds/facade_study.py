import math

import bpy

from your_package import polyhaven
from your_package.bl import camera, lighting
from your_package.bl.facade_attachments import build_attachments
from your_package.bl.facade_block import BUILDINGS
from your_package.bl.facade_building import build_building
from your_package.bl.facade_materials import build_ground_materials
from your_package.bl.props_layout import plan_props
from your_package.bl.road_decals import build_road_decals
from your_package.bl.road_paint import plan_marks
from your_package.bl.street_dressing import place_props
from your_package.bl.street_ground import build_street
from your_package.bl.street_plan import plan_street
from your_package.bl.world_api import PlayerStart, WorldSetup

SEED = 11
HDRI = "wide_street_01"
HDRI_STRENGTH = 0.8
SUN_STRENGTH = 3.0
SUN_AZIMUTH_DEG = -55.0
EXPOSURE = 0.0
WALK_Z = 0.15
EYE_H = 1.6
CAMERAS = {
    "eye": ((16.5, -24.0, EYE_H), (13.5, 0.0, EYE_H), 28.0, 0.2),
    "corner": ((38.0, -22.0, EYE_H), (24.0, 0.0, 4.5), 28.0, 0.0),
    "walk": ((-1.0, -1.8, EYE_H), (20.0, -0.5, 2.6), 28.0, 0.0),
    "entrance": ((8.4, -3.4, EYE_H), (10.6, 0.0, 1.9), 28.0, 0.0),
    "street": ((-22.0, -12.8, EYE_H), (45.0, -1.0, 5.0), 21.0, 0.0),
    "props": ((19.0, -4.6, EYE_H), (21.5, 0.0, 1.1), 28.0, 0.0),
}
START = (14.0, -13.6)
SUN_COLLECTION = "SunNoExport"


def _sun_setup() -> None:
    probe = lighting.set_hdri(polyhaven.ensure_hdri(HDRI, "2k"), HDRI_STRENGTH, 0.0)
    d0 = lighting.brightest_direction(probe, 0.0)
    rot = math.degrees(math.atan2(d0.y, d0.x)) + 180.0 - SUN_AZIMUTH_DEG
    hdr = lighting.set_hdri(polyhaven.ensure_hdri(HDRI, "2k"), HDRI_STRENGTH, rot)
    d = lighting.brightest_direction(hdr, -rot)
    d.x, d.y = -d.x, -d.y
    sun = lighting.add_sun(d, SUN_STRENGTH)
    keep = bpy.data.collections.new(SUN_COLLECTION)
    bpy.context.scene.collection.children.link(keep)
    keep.objects.link(sun)
    bpy.context.scene.collection.objects.unlink(sun)


def build() -> WorldSetup:
    ground = build_ground_materials()
    street = bpy.data.collections.new("Street")
    building = bpy.data.collections.new("Building")
    bpy.context.scene.collection.children.link(street)
    bpy.context.scene.collection.children.link(building)
    street_plan = plan_street()
    build_street(street_plan, ground, street)
    build_road_decals(plan_marks(street_plan), street, SEED)
    for i, spec in enumerate(BUILDINGS):
        build_building(spec, building, SEED + 10 * i)
    _sun_setup()
    keep_clear = [(c[0][0], c[0][1]) for c in CAMERAS.values()] + [START]
    props = bpy.data.collections.new("Props")
    bpy.context.scene.collection.children.link(props)
    plan = plan_props(SEED, keep_clear)
    place_props(plan, props)
    build_attachments(BUILDINGS, plan.spouts, plan.blades, plan.awnings, props)
    cams = {name: camera.add_camera(name, *args) for name, args in CAMERAS.items()}
    return WorldSetup(
        cameras=cams,
        start=PlayerStart((*START, WALK_Z), (16.0, 0.0)),
        exposure=EXPOSURE,
        glb_skip_collections=(SUN_COLLECTION,),
        export_lights=True,
        sky_hdr=True,
    )
