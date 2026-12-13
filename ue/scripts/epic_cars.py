import unreal

VEH_DIR = "/Game/CitySampleVehicles"
MAT_DIR = "/Game/FacadeEpic/Materials"
CARS = (("06", (0.55, 0.02, 0.02)), ("05", (0.02, 0.06, 0.30)), ("02", (0.03, 0.03, 0.035)))
YAW_OFFSET_DEG = 90.0
PAINT_SLOT = "veh_carPaint"
PAINT_PARAM = "BaseColor"
PAINT_VARIATION_SWITCH = "Paint Variation"
CLEAN_PAINT = {
    "Dust Amt PI": 0.0,
    "Dirt Amt PI": 0.0,
    "DirtSplatter Amt PI": 0.0,
    "Dust Opacity PI": 0.0,
    "Dirt Opacity PI": 0.0,
    "DirtSplatter Opacity PI": 0.0,
}
ELL = unreal.EditorLevelLibrary
SIDES = ("Front_L", "Front_R", "Rear_L", "Rear_R")


def _mesh(veh: str, name: str) -> unreal.StaticMesh | None:
    path = f"{VEH_DIR}/vehicle{veh}_Car/Mesh/{name}_vehCar_vehicle{veh}"
    return unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None


def _no_wheel(veh: str) -> unreal.StaticMesh:
    return unreal.load_asset(f"{VEH_DIR}/vehicle{veh}_Car/Mesh/SM_vehCar_vehicle{veh}_No_Wheel")


def _paint_instance(body: unreal.StaticMesh, tag: str, rgb: tuple[float, float, float]):
    slots = body.static_materials
    i = next(k for k, s in enumerate(slots) if str(s.material_slot_name) == PAINT_SLOT)
    parent = slots[i].material_interface
    unreal.EditorAssetLibrary.make_directory(MAT_DIR)
    name = f"MI_epic_car_{tag}"
    path = f"{MAT_DIR}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mic = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()
    )
    mic.set_editor_property("parent", parent)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
        mic, PAINT_PARAM, unreal.LinearColor(*rgb, 1.0)
    )
    unreal.MaterialEditingLibrary.set_material_instance_static_switch_parameter_value(
        mic, PAINT_VARIATION_SWITCH, False
    )
    for name_, value in CLEAN_PAINT.items():
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mic, name_, value
        )
    unreal.MaterialEditingLibrary.update_material_instance(mic)
    return i, mic


def _part(mesh: unreal.StaticMesh, loc: unreal.Vector, rot: unreal.Rotator, label: str):
    a = ELL.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    a.set_actor_label(label)
    a.static_mesh_component.set_editor_property("static_mesh", mesh)
    return a


def replace_cars() -> list[str]:
    old = sorted(
        (a for a in ELL.get_all_level_actors() if a.get_actor_label().startswith("car_sedan_")),
        key=lambda a: a.get_actor_label(),
    )
    report = []
    for n, (a, (veh, rgb)) in enumerate(zip(old, CARS, strict=False), start=1):
        loc = a.get_actor_location()
        yaw = a.get_actor_rotation().yaw + YAW_OFFSET_DEG
        o, e = a.get_actor_bounds(False)
        old_len = max(e.x, e.y) * 2
        ELL.destroy_actor(a)
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
        body_mesh = _no_wheel(veh)
        body = _part(body_mesh, loc, rot, f"caropic_{n:04d}")
        slot, mic = _paint_instance(body_mesh, f"{n:04d}", rgb)
        body.static_mesh_component.set_material(slot, mic)
        parts = [_mesh(veh, "SM_All_Trans")] + [_mesh(veh, f"SM_Wheel_{s}") for s in SIDES]
        parts += [_mesh(veh, f"SM_Brake_Pad_{s}") for s in ("L", "R")]
        for m in filter(None, parts):
            p = _part(m, loc, rot, f"caropic_{n:04d}_{m.get_name().split('_vehCar')[0]}")
            p.attach_to_actor(body, "", *(unreal.AttachmentRule.KEEP_WORLD,) * 3, False)
        b = body_mesh.get_bounds()
        report.append(
            f"car {n} vehicle{veh} yaw={yaw:.0f} old_len={old_len:.0f} "
            f"new_len={max(b.box_extent.x, b.box_extent.y) * 2:.0f} "
            f"new_w={min(b.box_extent.x, b.box_extent.y) * 2:.0f}"
        )
    return report
