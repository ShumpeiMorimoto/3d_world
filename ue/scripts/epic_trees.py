import re

import unreal

TREE_DIR = "/Game/Megaplant_Library/Tree_Ginkgo/Tree_Ginkgo_01"
VARIANTS = "ABCD"
LABEL = re.compile(r"tree_(\d{3})$")
ELL = unreal.EditorLevelLibrary


def _variant_height(mesh: unreal.SkeletalMesh) -> float:
    b = mesh.get_bounds()
    return b.box_extent.z * 2


def replace_trees() -> list[str]:
    meshes = {v: unreal.load_asset(f"{TREE_DIR}/Tree_Ginkgo_01_{v}") for v in VARIANTS}
    report = []
    for a in ELL.get_all_level_actors():
        m = LABEL.match(a.get_actor_label())
        if m is None:
            continue
        idx = int(m.group(1))
        loc, yaw = a.get_actor_location(), a.get_actor_rotation().yaw
        o, e = a.get_actor_bounds(False)
        old_h = o.z + e.z - loc.z
        var = VARIANTS[(idx - 1) % len(VARIANTS)]
        mesh = meshes[var]
        scale = old_h / _variant_height(mesh)
        ELL.destroy_actor(a)
        t = ELL.spawn_actor_from_class(
            unreal.SkeletalMeshActor, loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
        )
        t.set_actor_label(f"treeepic_{idx:03d}")
        t.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        comp = t.skeletal_mesh_component
        comp.set_editor_property("skinned_asset", mesh)
        comp.set_editor_property("cast_shadow", True)
        no, ne = t.get_actor_bounds(False)
        new_h = no.z + ne.z - loc.z
        report.append(f"{idx:03d} var={var} old_h={old_h:.0f} new_h={new_h:.0f} scale={scale:.3f}")
    return report
