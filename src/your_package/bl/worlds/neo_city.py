import bpy

from your_package.bl import (
    camera,
    city_ground,
    city_lights,
    city_materials,
    neon_lines,
    neon_signs,
    neon_text,
    night_sky,
    road_markings,
    sign_layout,
    simple_materials,
    storefront,
    street_props,
    tower_mesh,
)
from your_package.bl.city_layout import plan_city
from your_package.bl.kit_library import KitLibrary
from your_package.bl.world_api import PlayerStart, WorldSetup

SEED = 11
SIGN_SEED = 5
SKY_ZENITH = (0.008, 0.012, 0.04)
SKY_HORIZON = (0.1, 0.035, 0.09)
SKY_STRENGTH = 1.0
EXPOSURE = 0.0
WET = 0.4
WINDOW_GLOW = 3.0
SIGN_LIGHTS = 40
LAMP_LIGHTS = 14
EYE_Z = 1.65
WALK_Z = 0.15

VIEWER_ENV: dict[str, bool | float | list[float]] = {
    "glow": True,
    "glow_intensity": 0.8,
    "glow_bloom": 0.1,
    "fog_density": 0.006,
    "fog_color": [0.05, 0.06, 0.1],
    "ssr": True,
    "sky_energy": 0.3,
    "ambient_energy": 0.5,
}


def _collection(name: str) -> bpy.types.Collection:
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def build() -> WorldSetup:
    plan = plan_city(SEED)
    signs = sign_layout.plan_signs(plan, SIGN_SEED, SIGN_LIGHTS)
    night_sky.set_night_sky(SKY_ZENITH, SKY_HORIZON, 0.3, SKY_STRENGTH)

    city = _collection("City")
    kit = KitLibrary(
        "quaternius",
        "downtown-city-megakit",
        root_glob="x/Exports/glTF (Godot)",
        file_glob="*.gltf",
    )
    city_ground.build_ground(plan, city_materials.wet_asphalt(WET), city_materials.sidewalk(), city)
    road_markings.place_markings(plan, kit, city)

    mats = tower_mesh.TowerMaterials(
        tuple(city_materials.facade_material(i, WINDOW_GLOW) for i in range(9)),
        simple_materials.plain_material("roof", (0.03, 0.03, 0.035), 0.8),
        simple_materials.plain_material("podium", (0.035, 0.035, 0.04), 0.5, 0.4),
    )
    for i, tower in enumerate(plan.towers):
        tower_mesh.build_tower(tower, i, mats, city, tower.central, tower.central)
    shops = storefront.build_storefronts(list(plan.towers), kit, city, city, SEED)

    font = neon_text.load_font()
    sign_mats = neon_signs.SignMaterials()
    for i, spec in enumerate(signs):
        neon_signs.build_sign(spec, i, sign_mats, city, font)
    neon_lines.build_lines(plan, SEED, sign_mats, city)

    heads = street_props.place_furniture(plan.furniture, city)
    n_lights = city_lights.add_lights(signs, heads, LAMP_LIGHTS)
    print(
        f"[neo_city] towers={len(plan.towers)} signs={len(signs)} shops={shops} "
        f"furniture={len(plan.furniture)} lights={n_lights} font={font is not None}"
    )

    eye = camera.add_camera("eye", (8.6, -5.2, WALK_Z + EYE_Z), (-4.0, 40.0, 10.0), 24.0)
    avenue = camera.add_camera("avenue", (3.0, -35.0, 1.7), (0.0, 120.0, 14.0), 26.0)
    overview = camera.add_camera("overview", (-250.0, -330.0, 300.0), (10.0, 10.0, 20.0), 24.0)
    return WorldSetup(
        cameras={"eye": eye, "avenue": avenue, "overview": overview},
        start=PlayerStart((8.6, 5.2, WALK_Z), (6.0, 120.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
        viewer_env=VIEWER_ENV,
    )
