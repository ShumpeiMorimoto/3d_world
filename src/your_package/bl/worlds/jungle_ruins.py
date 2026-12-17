import bpy

from your_package.bl import (
    camera,
    jungr_ground,
    jungr_paving,
    jungr_water,
    lighting,
    procedural_sky,
)
from your_package.bl.jungr_jungle import CROWN
from your_package.bl.jungr_plan import Plan, plan_jungle
from your_package.bl.jungr_terrain import SEED
from your_package.bl.jungr_types import TREES
from your_package.bl.kit_library import CACHE_ROOT, KitLibrary
from your_package.bl.world_api import PlayerStart, WorldSetup

EXPOSURE = -0.3
SUN_STRENGTH = 2.6
SUN_ELEVATION = 52.0
SUN_AZIMUTH = 215.0
COLORMAP = CACHE_ROOT / "coded" / "jungle" / "colormap.png"
COLLIDE = frozenset({"bridge_rope", "bridge_stone", "stairs_grand"})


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
    lib = KitLibrary("coded", "", root_glob="jungle", file_glob="*.glb")
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)
    plan = plan_jungle()
    field = jungr_ground.height_field(plan.heights)
    spots = [(i.x, i.y, CROWN[i.name]) for i in plan.items if i.name in TREES]
    jungr_ground.build_ground(field, plan, spots, SEED)
    pz = plan.plaza
    jungr_paving.build_patch("PavePlaza", pz.x, pz.y, pz.w, pz.d, plan.heights, SEED + 11)
    jungr_paving.build_patch("PaveAvenue", 0.0, -31.0, 15.0, 36.0, plan.heights, SEED + 12)
    ledge = next(i for i in plan.items if i.name == "ledge_falls")
    jungr_water.build_water(plan.z_of(ledge))
    _place(plan, lib, coll)
    _use_colormap(lib)
    print(f"[jungle_ruins] items={len(plan.items)}")
    sx, sy, sz = plan.start
    eye = camera.add_camera("view", (sx, sy, sz + 1.65), (0.0, 40.0, 4.0), 28.0)
    return WorldSetup(
        cameras={"view": eye},
        start=PlayerStart(plan.start, (0.0, 40.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
