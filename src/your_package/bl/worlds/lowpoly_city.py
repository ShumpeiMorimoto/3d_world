import random
from dataclasses import dataclass

import bpy

from your_package.bl import (
    camera,
    char_static,
    city_people,
    frontage_layout,
    kit_variants,
    lighting,
    parked_cars,
    procedural_sky,
    shopfront_kit,
    street_furniture,
    town_grid,
    town_ground,
    town_shopfront,
)
from your_package.bl.kit_library import KitLibrary
from your_package.bl.town_buildings import BUILD_SCALE
from your_package.bl.world_api import PlayerStart, WorldSetup

SEED = 11
EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 42.0
SUN_AZIMUTH = 150.0
TILE_SCALE = town_grid.TILE
Z = town_grid.WALK_Z
COLOR_SHARE = 0.75
TINTS = ((1.0, 0.95, 0.72), (0.78, 1.0, 0.82), (0.8, 0.9, 1.0))
CHAR_SCALE = 2.4


@dataclass(frozen=True)
class Model:
    lib: str
    name: str
    scale: float
    front_deg: float = -90.0


PROPS = {
    "lamp": Model("roads", "light-square", 10.0, 90.0),
    "signal": Model("roads", "traffic-light", 9.0),
    "sign": Model("roads", "road-sign-street", 8.0),
    "tree": Model("sub", "tree-large", 9.0, 0.0),
    "bench": Model("kay", "bench", 3.8),
    "bin": Model("space", "barrel", 3.6, 0.0),
    "hydrant": Model("kay", "firehydrant", 3.8, 0.0),
    "planter": Model("sub", "planter", 0.55),
    "parasol": Model("com", "detail-parasol-a", 6.0, 0.0),
    "bush": Model("kay", "bush", 4.5, 0.0),
}
CAR_FRONT = -90.0
CAR_LIB = "cars"


def _libraries() -> dict[str, KitLibrary]:
    glb = "x/Models/GLB format"
    return {
        "com": KitLibrary("kenney", "city-kit-commercial", glb, "*.glb"),
        "roads": KitLibrary("kenney", "city-kit-roads", glb, "*.glb"),
        "cars": KitLibrary("kenney", "car-kit", glb, "*.glb"),
        "sub": KitLibrary("kenney", "city-kit-suburban", glb, "*.glb"),
        "space": KitLibrary("kenney", "space-kit", "x/Models/GLTF format", "*.glb"),
        "kay": KitLibrary("kaylousberg", "city-builder-bits", "x/*/Assets/gltf", "*.gltf"),
    }


def _put(
    libs: dict[str, KitLibrary],
    coll: bpy.types.Collection,
    m: Model,
    x: float,
    y: float,
    z: float,
    face_deg: float,
    scale: float = 1.0,
    collide: bool = False,
) -> None:
    libs[m.lib].place(
        m.name, coll, (x, y, z), face_deg - m.front_deg, collide=collide, scale=m.scale * scale
    )


def _roads(libs: dict[str, KitLibrary], coll: bpy.types.Collection) -> None:
    for t in town_grid.road_tiles():
        libs["roads"].place(t.kind, coll, (t.x, t.y, 0.0), t.rot_deg, scale=TILE_SCALE)


def _variants(lib: KitLibrary) -> list[bpy.types.Material]:
    lib.template("building-a")
    base = lib.material("colormap")
    assert base is not None
    out = [
        kit_variants.retextured_material(
            base, lib.pack_dir / "x/Models/Textures/variation-a.png", "colormap_peach"
        )
    ]
    out.append(
        kit_variants.retextured_material(
            base, lib.pack_dir / "x/Models/Textures/variation-b.png", "colormap_b"
        )
    )
    for i, t in enumerate(TINTS):
        out.append(
            kit_variants.tinted_texture_material(
                base, t, f"colormap_tint{i}", lib.pack_dir / "x/Models/Textures/variation-b.png"
            )
        )
    return out


def build() -> WorldSetup:
    rng = random.Random(SEED)
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    libs = _libraries()
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)
    town_ground.build_ground(SEED)
    _roads(libs, coll)

    lots = frontage_layout.layout(SEED)
    variants = _variants(libs["com"])
    for lot in lots:
        obj = libs["com"].place(
            lot.spec.name,
            coll,
            (lot.box.x, lot.box.y, Z),
            lot.box.rot_deg,
            collide=True,
            scale=BUILD_SCALE,
        )
        if rng.random() < COLOR_SHARE:
            kit_variants.assign(obj, rng.choice(variants))
    props = street_furniture.plan_furniture(SEED, lots)
    props += street_furniture.plan_park(SEED, props, lots)
    props += street_furniture.plan_yards(SEED, props, lots)
    for p in props:
        m = PROPS[p.kind]
        scale = p.scale
        name_m = m
        if p.kind == "tree" and rng.random() < 0.35:
            name_m = Model(m.lib, "tree-small", m.scale, m.front_deg)
        _put(libs, coll, name_m, p.x, p.y, Z, p.face_deg, scale)
    shops = town_shopfront.plan_shopfronts(SEED, lots, len(shopfront_kit.COLORS))
    shopfront_kit.build_shopfronts(shops, coll, Z)
    cars = parked_cars.plan_cars(SEED)
    people = city_people.plan_city_people(SEED, lots, props, cars)
    char_static.place_people(char_static.CharLibrary(), coll, people, lambda x, y: Z, CHAR_SCALE)
    for c in cars:
        libs[CAR_LIB].place(
            c.name,
            coll,
            (c.box.x, c.box.y, town_grid.ROAD_Z),
            c.face_deg - CAR_FRONT,
            collide=True,
            scale=parked_cars.CAR_SCALE,
        )
    print(
        f"[lowpoly_city] buildings={len(lots)} props={len(props)} "
        f"cars={len(cars)} people={len(people)} shops={len(shops)}"
    )

    eye = camera.add_camera("street", (-40.0, -6.0, Z + 1.65), (20.0, 0.0, 6.0), 24.0)
    return WorldSetup(
        cameras={"street": eye},
        start=PlayerStart((-40.0, -6.0, Z), (20.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
