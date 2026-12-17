import math
import random
from dataclasses import dataclass

import bpy

from your_package.bl import (
    camera,
    kit_variants,
    lighting,
    procedural_sky,
    village_ground,
    village_scatter,
)
from your_package.bl.char_static import CharLibrary
from your_package.bl.fields import Field2D
from your_package.bl.kit_library import KitLibrary
from your_package.bl.village_houses import CELL, house_parts
from your_package.bl.village_plan import PlacedHouse, plan_village
from your_package.bl.world_api import PlayerStart, WorldSetup

SEED = 5
EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 38.0
SUN_AZIMUTH = 130.0
GREEN_ROOF_SHARE = 0.35
CHAR_FRONT = -90.0
CHAR_SCALE = CELL
GREEN_TINT = (1.12, 1.0, 0.62)


@dataclass(frozen=True)
class Model:
    lib: str
    name: str
    scale: float = CELL
    front_deg: float = 0.0
    pivot_x: float = 0.0


PROPS = {
    "fountain": Model("town", "fountain-round"),
    "stall_red": Model("town", "stall-red"),
    "stall_green": Model("town", "stall-green"),
    "bench": Model("town", "stall-bench"),
    "lantern": Model("town", "lantern"),
    "cart": Model("town", "cart"),
    "fence": Model("town", "fence", pivot_x=0.46 * CELL),
    "fence_gate": Model("town", "fence-gate", pivot_x=0.46 * CELL),
    "barrel": Model("surv", "barrel"),
    "box": Model("surv", "box"),
    "pot": Model("nat", "pot_large"),
    "log_stack": Model("nat", "log_stack"),
}
KIND_SCALE = {
    "flower": 1.8,
    "crops_wheatStageB": 1.9,
    "crops_cornStageC": 1.5,
    "plant_bush": 3.0,
}


def _libraries() -> dict[str, KitLibrary]:
    return {
        "town": KitLibrary("kenney", "fantasy-town-kit", "x/Models/GLB format", "*.glb"),
        "nat": KitLibrary("kenney", "nature-kit", "x/Models/GLTF format", "*.glb"),
        "surv": KitLibrary("kenney", "survival-kit", "x/Models/GLB format", "*.glb"),
    }


def _join(objs: list[bpy.types.Object]) -> bpy.types.Object:
    objs[0].data = objs[0].data.copy()
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs):
        bpy.ops.object.join()
    return objs[0]


def _house(
    lib: KitLibrary, coll: bpy.types.Collection, h: PlacedHouse, ground: Field2D
) -> bpy.types.Object:
    rot = h.box.rot_deg
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    z = float(ground.sample(h.box.x, h.box.y)) - 0.05
    objs = []
    for p in house_parts(h.type):
        lx, ly = p.x * CELL, p.y * CELL
        loc = (h.box.x + c * lx - s * ly, h.box.y + s * lx + c * ly, z + p.z * CELL)
        objs.append(lib.place(p.name, coll, loc, rot + p.rot_deg, collide=True, scale=CELL))
    return _join(objs)


def _put_prop(libs: dict[str, KitLibrary], coll: bpy.types.Collection, ground: Field2D, p) -> None:
    m = PROPS[p.kind]
    c, s = math.cos(math.radians(p.face_deg)), math.sin(math.radians(p.face_deg))
    x, y = p.x - c * m.pivot_x, p.y - s * m.pivot_x
    libs[m.lib].place(
        m.name,
        coll,
        (x, y, float(ground.sample(p.x, p.y)) - 0.02),
        p.face_deg - m.front_deg,
        scale=m.scale * p.scale,
    )


def _put_item(libs: dict[str, KitLibrary], coll: bpy.types.Collection, ground: Field2D, it) -> None:
    prefix, name = it.kind.split(":")
    lib = libs["town" if prefix == "k" else "nat"]
    scale = CELL
    for key, v in KIND_SCALE.items():
        if key in name:
            scale = v
    lib.place(
        name,
        coll,
        (it.x, it.y, float(ground.sample(it.x, it.y)) - 0.03),
        it.rot_deg,
        scale=scale * it.scale,
    )


def _warm_greens(lib: KitLibrary) -> None:
    greens = []
    for name in lib.material_names():
        mat = lib.material(name)
        tree = mat.node_tree if mat is not None else None
        if tree is None:
            continue
        for node in tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                c = node.inputs["Base Color"].default_value
                if c[1] > 1.15 * c[0] and c[0] < 0.55:
                    greens.append(name)
    lib.tint_materials(greens, GREEN_TINT)


def build() -> WorldSetup:
    rng = random.Random(SEED)
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    libs = _libraries()
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)

    plan = plan_village(SEED)
    ground = village_ground.make_heights(SEED)
    village_ground.build_ground(ground, plan, SEED)

    houses = [_house(libs["town"], coll, h, ground) for h in plan.houses]
    base = libs["town"].material("colormap")
    assert base is not None
    green = kit_variants.retextured_material(
        base, libs["town"].pack_dir / "x/Models/Textures/variation-a.png", "colormap_green"
    )
    for obj in houses:
        if rng.random() < GREEN_ROOF_SHARE:
            kit_variants.assign(obj, green)
    for p in plan.props:
        _put_prop(libs, coll, ground, p)
    items = village_scatter.scatter_village(SEED, plan)
    for it in items:
        _put_item(libs, coll, ground, it)
    _warm_greens(libs["nat"])
    chars = CharLibrary()
    for p in plan.people:
        z = float(ground.sample(p.x, p.y))
        chars.place(
            p.kind, p.action, p.frame, coll, (p.x, p.y, z), p.face_deg - CHAR_FRONT, CHAR_SCALE
        )
    print(
        f"[fantasy_village] houses={len(plan.houses)} props={len(plan.props)} "
        f"items={len(items)} people={len(plan.people)}"
    )
    for h in plan.houses:
        print(f"[fantasy_village] {h.type.name} {h.box.x:.0f},{h.box.y:.0f} r={h.box.rot_deg:.0f}")

    eye = camera.add_camera("street", (-46.0, -1.0, 1.65), (10.0, 0.0, 2.5), 28.0)
    return WorldSetup(
        cameras={"street": eye},
        start=PlayerStart((-30.0, -0.8, float(ground.sample(-30.0, -0.8))), (20.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
