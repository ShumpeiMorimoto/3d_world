import bpy

from your_package.bl import camera, lighting, procedural_sky, wafuu_ground
from your_package.bl.char_static import CharLibrary
from your_package.bl.kit_library import CACHE_ROOT, KitLibrary
from your_package.bl.wafuu_plan import SEED, plan_wafuu_town
from your_package.bl.world_api import PlayerStart, WorldSetup

EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 38.0
SUN_AZIMUTH = 130.0
CHAR_FRONT = -90.0
CHAR_SCALE = 2.4
COLORMAP = CACHE_ROOT / "coded" / "wafuu" / "colormap.png"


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
    lib = KitLibrary("coded", "", root_glob="wafuu", file_glob="*.glb")
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)

    plan = plan_wafuu_town(SEED)
    heights = wafuu_ground.make_heights(SEED)
    wafuu_ground.build_ground(heights, plan, SEED)
    wafuu_ground.build_water()
    for it in plan.items:
        z = float(heights.sample(it.x, it.y)) + it.z
        obj = lib.place(it.name, coll, (it.x, it.y, z), it.rot_deg, scale=it.scale)
        if it.name in ("taikobashi", "ishidan"):
            obj.name += "-col"
    _use_colormap(lib)
    chars = CharLibrary()
    for p in plan.people:
        z = float(heights.sample(p.x, p.y)) + p.z_off
        chars.place(
            p.kind, p.action, p.frame, coll, (p.x, p.y, z), p.face_deg - CHAR_FRONT, CHAR_SCALE
        )
    counts: dict[str, int] = {}
    for it in plan.items:
        counts[it.name] = counts.get(it.name, 0) + 1
    print(f"[wafuu_town] items={len(plan.items)} people={len(plan.people)} {counts}")
    eye = camera.add_camera("street", (-44.0, -1.0, 1.65), (10.0, 0.0, 2.5), 28.0)
    return WorldSetup(
        cameras={"street": eye},
        start=PlayerStart((-44.0, -0.8, float(heights.sample(-44.0, -0.8))), (20.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
