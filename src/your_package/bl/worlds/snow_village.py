import bpy

from your_package.bl import camera, lighting, procedural_sky, snowv_cable, snowv_ground
from your_package.bl.kit_library import CACHE_ROOT, KitLibrary
from your_package.bl.snowv_plan import Plan, plan_snow
from your_package.bl.snowv_terrain import SEED
from your_package.bl.world_api import PlayerStart, WorldSetup

EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 32.0
SUN_AZIMUTH = 205.0
COLORMAP = CACHE_ROOT / "coded" / "snow" / "colormap.png"
COLLIDE = frozenset({"bridge_plank", "bridge_stone", "stairs_slope"})


def _use_colormap(lib: KitLibrary) -> None:
    mat = lib.material("colormap")
    tree = mat.node_tree if mat is not None else None
    assert tree is not None
    image = bpy.data.images.load(str(COLORMAP))
    for node in tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image = image
            node.interpolation = "Closest"


def _place(plan: Plan, lib: KitLibrary, coll: bpy.types.Collection) -> None:
    for it in plan.items:
        lib.place(
            it.name, coll, (it.x, it.y, plan.z_of(it)), it.rot_deg, collide=it.name in COLLIDE
        )


def build() -> WorldSetup:
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    lib = KitLibrary("coded", "", root_glob="snow", file_glob="*.glb")
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)
    plan = plan_snow(SEED)
    field = snowv_ground.height_field(plan.heights)
    sun = (sun_dir.x, sun_dir.y, sun_dir.z)
    snowv_ground.build_ground(field, plan.worn, plan.trails, plan.yards, plan.tree_spots, sun, SEED)
    snowv_cable.build_cables(plan.ropeway.cables)
    _place(plan, lib, coll)
    _use_colormap(lib)
    print(f"[snow_village] items={len(plan.items)}")
    sx, sy, sz = plan.start
    eye = camera.add_camera("view", (sx, sy, sz + 1.65), (plan.plaza[0], plan.plaza[1], 3.0), 28.0)
    return WorldSetup(
        cameras={"view": eye},
        start=PlayerStart(plan.start, plan.plaza),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
