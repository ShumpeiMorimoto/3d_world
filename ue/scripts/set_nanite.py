import sys

import unreal

SMES = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
MODE = sys.argv[1] if len(sys.argv) > 1 else "off"


def opaque_only(mesh: unreal.StaticMesh) -> bool:
    for slot in mesh.get_editor_property("static_materials"):
        mi = slot.get_editor_property("material_interface")
        if mi is None:
            return False
        base = mi.get_base_material() if hasattr(mi, "get_base_material") else mi
        if base.get_editor_property("blend_mode") != unreal.BlendMode.BLEND_OPAQUE:
            return False
    return True


def run() -> None:
    changed = on = 0
    for path in unreal.EditorAssetLibrary.list_assets("/Game/Facade", True, False):
        mesh = unreal.load_asset(path)
        if not isinstance(mesh, unreal.StaticMesh):
            continue
        want = MODE == "on" and opaque_only(mesh)
        settings = SMES.get_nanite_settings(mesh)
        if settings.enabled != want:
            settings.enabled = want
            SMES.set_nanite_settings(mesh, settings, apply_changes=True)
            changed += 1
        on += int(want)
    unreal.EditorAssetLibrary.save_directory("/Game/Facade", only_if_is_dirty=True)
    unreal.log(f"NANITE mode={MODE} changed={changed} enabled={on}")


run()
