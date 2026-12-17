import bpy

from your_package.bl import camera, cove_ground, cove_sea, lighting, procedural_sky
from your_package.bl.cove_plan import Plan, plan_cove
from your_package.bl.cove_terrain import SEED
from your_package.bl.kit_library import CACHE_ROOT, KitLibrary
from your_package.bl.world_api import PlayerStart, WorldSetup

EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 40.0
SUN_AZIMUTH = 205.0
COLORMAP = CACHE_ROOT / "coded" / "cove" / "colormap.png"
COLLIDE = frozenset(
    {"pier_straight", "pier_end", "pier_stairs", "bridge_wood", "cliff_stairs", "fort_wall"}
)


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
            it.name,
            coll,
            (it.x, it.y, plan.z_of(it)),
            it.rot_deg,
            collide=it.name in COLLIDE,
        )


def build() -> WorldSetup:
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    lib = KitLibrary("coded", "", root_glob="cove", file_glob="*.glb")
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)
    plan = plan_cove(SEED)
    field = cove_ground.height_field(plan.heights)
    cove_ground.build_ground(field, plan.worn, plan.trails, plan.yards, SEED)
    cove_sea.build_sea(field)
    _place(plan, lib, coll)
    _use_colormap(lib)
    print(f"[cove] items={len(plan.items)}")
    start = plan.start
    eye = camera.add_camera("view", (start[0], start[1], start[2] + 1.65), (0.0, 40.0, 3.0), 28.0)
    return WorldSetup(
        cameras={"view": eye},
        start=PlayerStart(start, (0.0, 40.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
