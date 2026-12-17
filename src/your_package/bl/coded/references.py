from pathlib import Path

from your_package.bl.coded.sheet import SheetItem
from your_package.bl.coded.style import STYLE

GLB = "x/Models/GLB format"
UNIT_M = {"fantasy-town-kit": 2.4, "city-kit-commercial": 8.0, "car-kit": 1.764, "pirate-kit": 0.9}


def kenney_items(kenney_root: Path, kind: str) -> list[SheetItem]:
    items = []
    for pack, name, height in STYLE[kind].refs:
        path = kenney_root / pack / GLB / f"{name}.glb"
        if not path.exists():
            continue
        if pack in UNIT_M:
            items.append(SheetItem(f"K:{name}", path, unit_m=UNIT_M[pack]))
        else:
            items.append(SheetItem(f"K:{name}", path, height))
    return items
