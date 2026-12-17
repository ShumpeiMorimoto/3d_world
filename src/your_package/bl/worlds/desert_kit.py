import math
import random
from dataclasses import dataclass

import bpy

from your_package.bl import (
    camera,
    char_static,
    desert_cloth,
    desert_people,
    kit_variants,
    lighting,
    procedural_sky,
    settlement_backdrop,
    settlement_ground,
)
from your_package.bl.fields import Field2D
from your_package.bl.footprint import Box
from your_package.bl.kit_library import KitLibrary
from your_package.bl.settlement_layout import (
    BuildingSpec,
    Placed,
    Plan,
    PropField,
    PropSpec,
    facade_clutter,
    layout_buildings,
    scatter_ring,
)
from your_package.bl.world_api import PlayerStart, WorldSetup

SEED = 7
EXPOSURE = -0.6
SUN_STRENGTH = 3.0
SUN_ELEVATION = 30.0
SUN_AZIMUTH = 335.0
ANKER_WALLS = ("Beige 1", "Beige 2", "Beige 3")
ANKER_WALL_TINT = (0.94, 0.87, 0.73)
PLAN = Plan()
CHAR_SCALE = 2.4
STALL_SPOTS = ((-9.0, 10.0, -90.0), (9.0, 10.0, -90.0), (-9.0, -10.0, 90.0), (9.0, -10.0, 90.0))
WELL_POS = (2.0, 5.5)


@dataclass(frozen=True)
class Model:
    lib: str
    name: str
    scale: float = 1.0
    front_deg: float = -90.0
    collide: bool = True
    sink: float = 0.0


BUILDINGS = (
    Model("an", "Small Building A", front_deg=90.0),
    Model("an", "Medium Building A", front_deg=90.0),
    Model("an", "Medium Building B", front_deg=90.0),
    Model("an", "Large Building A"),
    Model("an", "Large Building B"),
    Model("an", "Large Building C", front_deg=90.0),
    Model("an", "Large Building D", front_deg=90.0),
    Model("im", "SM_Bld_Adobe_House_Small", scale=1.5),
    Model("im", "SM_Bld_TerraceHouse", scale=1.3),
)
PROPS = {
    "barrel": Model("im", "SM_Prop_Barrel", scale=1.1),
    "crate": Model("im", "SM_Prop_Crate", scale=1.2),
    "crate_large": Model("im", "SM_Prop_Crate_Large", scale=1.1),
    "pots": Model("im", "SM_Prop_ClayPots_Set", scale=1.3, collide=False),
    "anker_barrel": Model("an", "Barrel"),
    "palm": Model("im", "SM_Nat_Palm_Date", scale=1.6),
    "palm_tall": Model("im", "SM_Nat_Palm_Tall_A", scale=2.2),
    "cactus": Model("im", "SM_Nat_Cactus_Saguaro", scale=1.5),
    "rock": Model("im", "SM_Nat_Rock_Boulder_Small", scale=1.0, sink=0.25),
    "dune": Model("im", "SM_Nat_Dune_Small", scale=5.0, collide=False, sink=0.5),
    "sand_rock_a": Model("sv", "rock-sand-a", scale=2.4, collide=False),
    "sand_rock_b": Model("sv", "rock-sand-b", scale=2.4, collide=False),
    "sand_rock_c": Model("sv", "rock-sand-c", scale=2.4, collide=False),
    "bucket": Model("sv", "bucket", scale=2.4, collide=False),
    "chest": Model("sv", "chest", scale=2.4),
    "box": Model("sv", "box", scale=2.4),
    "bedroll": Model("sv", "bedroll", scale=2.4, collide=False),
    "cactus_short": Model("nat", "cactus_short", scale=2.4),
    "cactus_tall": Model("nat", "cactus_tall", scale=2.4),
}
STALL = Model("im", "SM_Bld_MarketStall_Spice", scale=1.2)
WELL = Model("im", "SM_Bld_WaterWell", scale=1.1)
FACADE = (
    PropSpec("barrel", 0.45, (0.9, 1.0), 3.0),
    PropSpec("anker_barrel", 0.5, (1.0, 1.0), 1.0),
    PropSpec("crate", 0.5, (0.9, 1.1), 3.0),
    PropSpec("crate_large", 0.8, (0.9, 1.0), 1.5),
    PropSpec("pots", 0.8, (0.9, 1.1), 2.0),
    PropSpec("bucket", 0.4, (0.9, 1.1), 1.0),
    PropSpec("chest", 0.6, (0.9, 1.1), 0.8),
    PropSpec("box", 0.5, (0.9, 1.1), 1.2),
    PropSpec("sand_rock_a", 0.6, (0.7, 1.2), 1.5),
    PropSpec("sand_rock_b", 0.6, (0.7, 1.2), 1.5),
    PropSpec("cactus_short", 0.5, (0.8, 1.2), 1.2),
    PropSpec("bedroll", 0.6, (1.0, 1.0), 0.6),
)
WALL_TINTS = (
    (1.0, 1.0, 1.0),
    (1.0, 0.7, 0.56),
    (1.0, 0.84, 0.42),
    (0.68, 0.8, 1.0),
    (0.74, 0.94, 0.68),
)


def _libraries() -> dict[str, KitLibrary]:
    return {
        "im": KitLibrary(
            "imersa",
            "desert-low-poly-pack-free",
            root_glob="x/*/GLB",
            file_glob="*/*.glb",
            center_xy=True,
        ),
        "an": KitLibrary(
            "anker",
            "low-poly-desert-buildings",
            root_glob="x/*",
            file_glob="*/*.fbx",
            center_xy=True,
        ),
        "sv": KitLibrary("kenney", "survival-kit", "x/Models/GLB format", "*.glb"),
        "nat": KitLibrary("kenney", "nature-kit", "x/Models/GLTF format", "*.glb"),
    }


class Dresser:
    def __init__(
        self, libs: dict[str, KitLibrary], coll: bpy.types.Collection, ground: Field2D
    ) -> None:
        self.libs = libs
        self.coll = coll
        self.ground = ground

    def put(
        self, m: Model, x: float, y: float, rot_deg: float, scale: float = 1.0
    ) -> bpy.types.Object:
        w, d, _ = self.libs[m.lib].size(m.name)
        r = max(w, d) * m.scale * scale / 2
        z = max(float(self.ground.sample(x + dx, y + dy)) for dx in (-r, r) for dy in (-r, r))
        return self.libs[m.lib].place(
            m.name,
            self.coll,
            (x, y, z - 0.04 - m.sink * scale),
            rot_deg,
            collide=m.collide,
            scale=m.scale * scale,
        )


def _specs(libs: dict[str, KitLibrary]) -> list[BuildingSpec]:
    out = []
    for m in BUILDINGS:
        w, d, _ = libs[m.lib].size(m.name)
        out.append(BuildingSpec(m.name, w * m.scale, d * m.scale, m.front_deg))
    return out


def _plaza(dress: Dresser) -> list[Placed]:
    fixtures: list[Placed] = []
    sw, sd, _ = dress.libs[STALL.lib].size(STALL.name)
    sw, sd = sw * STALL.scale, sd * STALL.scale
    for x, y, face in STALL_SPOTS:
        box = Box(x, y, face + 90.0, sw, sd)
        fixtures.append(Placed(STALL.name, box, face))
        dress.put(STALL, x, y, face + 90.0)
    ww, wd, _ = dress.libs[WELL.lib].size(WELL.name)
    fixtures.append(Placed(WELL.name, Box(*WELL_POS, 0.0, ww * WELL.scale, wd * WELL.scale), 0.0))
    dress.put(WELL, *WELL_POS, 0.0)
    return fixtures


def _scatter_outskirts(rng: random.Random, field: PropField, dress: Dresser) -> None:
    layers = (
        ("palm", 1.6, (0.9, 1.3), 30, 18.0, 95.0),
        ("palm_tall", 1.6, (0.9, 1.3), 26, 18.0, 105.0),
        ("cactus", 0.8, (0.8, 1.3), 22, 25.0, 110.0),
        ("cactus_tall", 0.8, (0.8, 1.3), 16, 22.0, 100.0),
        ("rock", 1.8, (1.2, 2.6), 36, 22.0, 100.0),
        ("sand_rock_c", 0.8, (0.8, 1.8), 40, 14.0, 80.0),
        ("dune", 6.0, (1.0, 1.8), 14, 55.0, 110.0),
    )
    for key, radius, scale, count, r0, r1 in layers:
        spec = PropSpec(key, radius, scale)
        n = scatter_ring(rng, field, spec, count, r0, r1)
        print(f"[desert_kit] {key}={n}")
    for p in field.items:
        if p.key in PROPS:
            dress.put(PROPS[p.key], p.x, p.y, p.rot_deg, p.scale)


def build() -> WorldSetup:
    rng = random.Random(SEED)
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    libs = _libraries()
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 0.6)

    specs = _specs(libs)
    placed = layout_buildings(rng, specs, PLAN)
    placed += settlement_backdrop.layout_backdrop(rng, specs, PLAN, placed)
    print(f"[desert_kit] buildings={len(placed)}")
    heights = settlement_ground.make_heights(SEED, 75.0, 175.0, 24.0)
    boxes = [p.box for p in placed]
    plaza_boxes = [Box(x, y, 0, 3.4, 3.0) for x, y in ((-9, 10), (9, 10), (-9, -10), (9, -10))]
    settlement_ground.build_ground(
        heights, boxes + plaza_boxes, PLAN.street_half, PLAN.plaza_half, SEED
    )
    dress = Dresser(libs, coll, heights)
    by_name = {m.name: m for m in BUILDINGS}
    tint_cache: dict[tuple[str, tuple[float, float, float]], bpy.types.Material] = {}
    for p in placed:
        obj = dress.put(by_name[p.key], p.box.x, p.box.y, p.box.rot_deg)
        tint = rng.choice(WALL_TINTS)
        if tint != WALL_TINTS[0]:
            prefix = "Beige" if by_name[p.key].lib == "an" else ""
            kit_variants.tint_object(obj, tint, tint_cache, prefix)

    field = PropField(placed)
    fixtures = _plaza(dress)
    field.boxes += [f.box for f in fixtures]
    field.keepout = [
        Box(0.0, 0.0, 0.0, 2 * (PLAN.street_len + 10.0), 2 * PLAN.street_half),
        Box(0.0, 0.0, 0.0, 2 * (PLAN.plaza_half - 1.6), 2 * (PLAN.plaza_half - 1.6)),
    ]
    libs["an"].tint_materials(ANKER_WALLS, ANKER_WALL_TINT)
    facade_clutter(rng, field, placed, FACADE)
    _scatter_outskirts(rng, field, dress)
    print(f"[desert_kit] props={len(field.items)}")
    cloths = desert_cloth.plan_cloth(rng, placed, STALL_SPOTS, field.boxes)
    desert_cloth.build_cloths(cloths, coll, lambda x, y: float(heights.sample(x, y)))
    print(f"[desert_kit] cloths={len(cloths)}")
    people = desert_people.plan_desert_people(
        SEED, placed, field.boxes, field.items, PLAN, STALL_SPOTS, WELL_POS
    )
    char_static.place_people(
        char_static.CharLibrary(),
        coll,
        people,
        lambda x, y: float(heights.sample(x, y)),
        CHAR_SCALE,
    )
    print(f"[desert_kit] people={len(people)}")

    def gz(x: float, y: float) -> float:
        return float(heights.sample(x, y))

    eye = camera.add_camera("street", (-44.0, -1.6, gz(-44, -1.6) + 1.7), (8.0, 0.5, 2.6), 26.0)
    overview = camera.add_camera("overview", (-42.0, -46.0, 30.0), (0.0, 4.0, 1.5), 28.0)
    near = min(placed, key=lambda p: (abs(p.box.x) + abs(p.box.y)) if p.box.y > 0 else 1e9)
    fx, fy = math.cos(math.radians(near.face_deg)), math.sin(math.radians(near.face_deg))
    cx = near.box.x + fx * (near.box.d / 2 + 8.0) - fy * 5.0
    cy = near.box.y + fy * (near.box.d / 2 + 8.0) + fx * 5.0
    detail = camera.add_camera(
        "detail", (cx, cy, gz(cx, cy) + 1.7), (near.box.x, near.box.y, 2.0), 30.0
    )
    return WorldSetup(
        cameras={"street": eye, "overview": overview, "detail": detail},
        start=PlayerStart((-12.0, -1.5, gz(-12, -1.5)), (60.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
