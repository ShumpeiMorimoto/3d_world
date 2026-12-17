import bpy

from your_package.bl import camera, lighting, neocity_ground, procedural_sky
from your_package.bl.char_static import CharLibrary
from your_package.bl.kit_library import CACHE_ROOT, KitLibrary
from your_package.bl.neocity_plan import SEED, plan_neocity
from your_package.bl.world_api import PlayerStart, WorldSetup

EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 42.0
SUN_AZIMUTH = 150.0
CHAR_FRONT = -90.0
CHAR_SCALE = 2.4
COLORMAP = CACHE_ROOT / "coded" / "neocity" / "colormap.png"


def _use_colormap(lib: KitLibrary) -> None:
    mat = lib.material("colormap")
    tree = mat.node_tree if mat is not None else None
    assert tree is not None
    image = bpy.data.images.load(str(COLORMAP))
    for node in tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image = image
            node.interpolation = "Closest"


def build() -> WorldSetup:
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    lib = KitLibrary("coded", "", root_glob="neocity", file_glob="*.glb")
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)
    plan = plan_neocity(SEED)
    neocity_ground.build_ground(SEED)
    for it in plan.items:
        lib.place(it.name, coll, (it.x, it.y, it.z), it.rot_deg)
    _use_colormap(lib)
    chars = CharLibrary()
    for p in plan.people:
        chars.place(
            p.kind,
            p.action,
            p.frame,
            coll,
            (p.x, p.y, p.z_off),
            p.face_deg - CHAR_FRONT,
            CHAR_SCALE,
        )
    print(f"[neocity] items={len(plan.items)} people={len(plan.people)}")
    eye = camera.add_camera("street", (-70.0, -12.4, 1.65), (40.0, 0.0, 10.0), 26.0)
    return WorldSetup(
        cameras={"street": eye},
        start=PlayerStart((-70.0, -12.4, 0.0), (40.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
