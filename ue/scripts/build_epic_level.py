import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unreal  # noqa: E402
from epic_cars import replace_cars  # noqa: E402
from epic_trees import replace_trees  # noqa: E402
from scene_constants import MAP  # noqa: E402

EPIC_MAP = "/Game/Maps/FacadeEpic"


def run() -> None:
    ell = unreal.EditorLevelLibrary
    ell.load_level(MAP)
    unreal.EditorLoadingAndSavingUtils.save_map(ell.get_editor_world(), EPIC_MAP)
    ell.load_level(EPIC_MAP)
    for line in replace_trees():
        unreal.log(f"EPIC tree {line}")
    for line in replace_cars():
        unreal.log(f"EPIC {line}")
    ell.save_current_level()
    unreal.EditorAssetLibrary.save_directory("/Game/FacadeEpic", only_if_is_dirty=True)
    unreal.log("EPIC done")


run()
