import unreal

EMISSIVE_MATERIAL_PREFIXES = ("ceiling_light", "shop_light")


def mark_emissive_light_sources() -> int:
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        comp = a.static_mesh_component
        names = [m.get_name() for m in comp.get_materials() if m is not None]
        if any(name.startswith(EMISSIVE_MATERIAL_PREFIXES) for name in names):
            comp.set_editor_property("emissive_light_source", True)
            n += 1
    return n
