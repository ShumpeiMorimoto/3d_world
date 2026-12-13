import os
import time

import unreal

GLB = "C:/Users/black/Documents/3d_world/godot/worlds/facade_study.glb"
MAP = "/Game/Maps/FacadeStudy"
DEST = "/Game/Facade"
SCRATCH_MAP = "/Game/ImportScratch/Empty"


def run() -> None:
    t0 = time.time()
    unreal.get_default_object(unreal.InterchangeGenericMeshPipeline).set_editor_property(
        "build_nanite", False
    )
    lvl = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    lvl.new_level(SCRATCH_MAP)
    for path in (DEST, "/Game/Maps"):
        if unreal.EditorAssetLibrary.does_directory_exist(path):
            unreal.EditorAssetLibrary.delete_directory(path)
    stale = os.path.join(
        unreal.SystemLibrary.get_project_content_directory(), "Maps", "FacadeStudy.umap"
    )
    if os.path.exists(stale):
        os.remove(stale)
    lvl.new_level(MAP)
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    src = mgr.create_source_data(GLB)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.replace_existing = True
    ok = mgr.import_scene(DEST, src, params)
    mgr.wait_until_all_tasks_done(False)
    unreal.EditorAssetLibrary.save_directory(DEST, only_if_is_dirty=False)
    unreal.log(f"IMPORT_RESULT {ok} {time.time() - t0:.1f}s")
    unreal.EditorLevelLibrary.save_current_level()
    unreal.EditorAssetLibrary.delete_directory("/Game/ImportScratch")


run()
