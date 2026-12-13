import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unreal  # noqa: E402
from emissive_sources import mark_emissive_light_sources  # noqa: E402
from panel_lights import configure_panel_lights  # noqa: E402
from scene_constants import (  # noqa: E402
    CAMERAS,
    EXPOSURE_EV,
    MAP,
    SKY_ASSET,
    SKY_HDR,
    SKY_LIGHT_ASSET,
    SKY_LIGHT_HDR,
    SKY_SCALE,
    SKY_YAW_DEG,
    SUN_LUX,
    sun_forward,
    to_ue,
)
from sky_material import build_dome_material, import_cubemap  # noqa: E402

ELL = unreal.EditorLevelLibrary


def root_of(actor: unreal.Actor) -> unreal.Actor:
    while (p := actor.get_attach_parent_actor()) is not None:
        actor = p
    return actor


def drop_duplicate_scene() -> None:
    actors = ELL.get_all_level_actors()
    scenes = [a for a in actors if a.get_actor_label() == "Scene"]
    extra = {a.get_path_name() for a in scenes[1:]}
    for a in actors:
        if root_of(a).get_path_name() in extra:
            ELL.destroy_actor(a)


def hide_collision_proxies() -> int:
    n = 0
    for a in ELL.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor) or a.get_actor_label() == "SkyDome":
            continue
        proxy = a.get_actor_label().endswith("-colonly")
        if a.static_mesh_component.static_mesh is None:
            unreal.log(f"BUILD destroy_no_mesh {a.get_actor_label()}")
            ELL.destroy_actor(a)
            continue
        a.set_actor_hidden_in_game(proxy)
        a.static_mesh_component.set_editor_property("visible", not proxy)
        a.set_is_temporarily_hidden_in_editor(proxy)
        n += int(proxy)
    return n


def spawn(cls: type, loc: unreal.Vector, rot: unreal.Rotator, label: str) -> unreal.Actor:
    a = ELL.spawn_actor_from_class(cls, loc, rot)
    a.set_actor_label(label)
    return a


def add_lights() -> None:
    sun = spawn(
        unreal.DirectionalLight,
        unreal.Vector(0, 0, 5000),
        unreal.MathLibrary.find_look_at_rotation(unreal.Vector(0, 0, 0), sun_forward()),
        "Sun",
    )
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity", SUN_LUX)
    c.set_editor_property("light_source_angle", 1.0)
    c.set_editor_property("light_color", unreal.Color(255, 231, 207, 255))
    sky = spawn(unreal.SkyLight, unreal.Vector(0, 0, 5000), unreal.Rotator(0, 0, 0), "SkyLight")
    sc = sky.get_component_by_class(unreal.SkyLightComponent)
    sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    sc.set_editor_property("cubemap", unreal.load_asset(SKY_LIGHT_ASSET))
    sc.set_editor_property("source_cubemap_angle", SKY_YAW_DEG)
    sc.set_editor_property("intensity", SKY_SCALE)
    sc.set_editor_property("real_time_capture", False)
    sc.set_editor_property("cubemap_resolution", 1024)
    sc.recapture_sky()


def add_dome(mat: unreal.Material) -> None:
    dome = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), "SkyDome")
    comp = dome.static_mesh_component
    comp.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Sphere"))
    inst = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MI_SkyDome",
        "/Game/Sky",
        unreal.MaterialInstanceConstant,
        unreal.MaterialInstanceConstantFactoryNew(),
    )
    inst.set_editor_property("parent", mat)
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
        inst, "YawTurns", SKY_YAW_DEG / 360.0
    )
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
        inst, "Gain", SKY_SCALE
    )
    comp.set_material(0, inst)
    dome.set_actor_scale3d(unreal.Vector(40000, 40000, 40000))
    comp.set_editor_property("cast_shadow", False)
    comp.set_editor_property("affect_indirect_lighting_while_hidden", False)


def add_post_process() -> None:
    ppv = spawn(
        unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), "PostProcess"
    )
    ppv.set_editor_property("unbound", True)
    s = ppv.get_editor_property("settings")
    props = {
        "override_dynamic_global_illumination_method": True,
        "dynamic_global_illumination_method": unreal.DynamicGlobalIlluminationMethod.LUMEN,
        "override_reflection_method": True,
        "reflection_method": unreal.ReflectionMethod.LUMEN,
        "override_auto_exposure_method": True,
        "auto_exposure_method": unreal.AutoExposureMethod.AEM_MANUAL,
        "override_camera_iso": True,
        "camera_iso": 100.0,
        "override_camera_shutter_speed": True,
        "camera_shutter_speed": 1.0,
        "override_depth_of_field_fstop": True,
        "depth_of_field_fstop": 1.0,
        "override_auto_exposure_bias": True,
        "auto_exposure_bias": EXPOSURE_EV,
        "override_bloom_intensity": True,
        "bloom_intensity": 0.0,
        "override_vignette_intensity": True,
        "vignette_intensity": 0.0,
        "override_motion_blur_amount": True,
        "motion_blur_amount": 0.0,
        "override_lens_flare_intensity": True,
        "lens_flare_intensity": 0.0,
        "override_ambient_occlusion_intensity": True,
        "ambient_occlusion_intensity": 0.0,
        "override_film_grain_intensity": True,
        "film_grain_intensity": 0.0,
        "override_scene_fringe_intensity": True,
        "scene_fringe_intensity": 0.0,
    }
    for k, v in props.items():
        s.set_editor_property(k, v)
    ppv.set_editor_property("settings", s)


def add_sun_probe() -> None:
    f = sun_forward()
    loc = unreal.Vector(1400.0, 1360.0, 160.0)
    rot = unreal.MathLibrary.find_look_at_rotation(loc, loc - f * 1000.0)
    cam = spawn(unreal.CineCameraActor, loc, rot, "Cam_sun")
    cam.set_editor_property("tags", [unreal.Name("pose_sun")])
    cam.get_cine_camera_component().set_editor_property("current_focal_length", 28.0)


def add_cameras() -> None:
    add_sun_probe()
    for name, (loc, tgt, focal) in CAMERAS.items():
        rot = unreal.MathLibrary.find_look_at_rotation(to_ue(loc), to_ue(tgt))
        cam = spawn(unreal.CineCameraActor, to_ue(loc), rot, f"Cam_{name}")
        cam.set_editor_property("tags", [unreal.Name(f"pose_{name}")])
        c = cam.get_cine_camera_component()
        c.set_editor_property("filmback", unreal.CameraFilmbackSettings(36.0, 20.25))
        c.set_editor_property("current_focal_length", focal)
        c.set_editor_property("constrain_aspect_ratio", True)


def run() -> None:
    ELL.load_level(MAP)
    drop_duplicate_scene()
    unreal.log(f"BUILD hidden_proxies={hide_collision_proxies()}")
    unreal.log(f"BUILD emissive_sources={mark_emissive_light_sources()}")
    lit, shadowed = configure_panel_lights()
    unreal.log(f"BUILD panel_lights={lit} shadowed={shadowed}")
    if unreal.EditorAssetLibrary.does_directory_exist("/Game/Sky"):
        unreal.EditorAssetLibrary.delete_directory("/Game/Sky")
    cube = import_cubemap(SKY_HDR, SKY_ASSET)
    import_cubemap(SKY_LIGHT_HDR, SKY_LIGHT_ASSET)
    mat = build_dome_material(cube)
    for a in ELL.get_all_level_actors():
        if a.get_actor_label() in (
            "Sun",
            "SkyLight",
            "SkyDome",
            "PostProcess",
        ) or a.get_actor_label().startswith("Cam_"):
            ELL.destroy_actor(a)
    add_lights()
    add_dome(mat)
    add_post_process()
    add_cameras()
    ELL.save_current_level()
    unreal.EditorAssetLibrary.save_directory("/Game/Sky", only_if_is_dirty=False)
    unreal.log("BUILD done")


run()
