import math

import bpy

from your_package.bl.kit_library import KitLibrary

DESK_SCALE = 0.62
CHAIR_SCALE = 0.426
CHAIR_OFFSET = 0.95

# (x, y, desk yaw): the desk's back (monitor side, local +Y) faces the wall
WORKSTATIONS = (
    (24.5, -5.3, 180.0),
    (28.0, -5.3, 180.0),
    (23.15, 3.8, 90.0),
    (23.15, -3.8, 90.0),
)


def furniture_library() -> KitLibrary:
    return KitLibrary(
        "ai3d",
        "furniture",
        root_glob="../furniture",
        file_glob="*.glb",
        center_xy=True,
        ground=True,
        unique_materials=True,
    )


def place_workstations(lib: KitLibrary, coll: bpy.types.Collection) -> None:
    for x, y, yaw in WORKSTATIONS:
        lib.place("desk", coll, (x, y, 0.0), yaw, collide=True, scale=DESK_SCALE)
        a = math.radians(yaw)
        pos = (x + CHAIR_OFFSET * math.sin(a), y - CHAIR_OFFSET * math.cos(a), 0.0)
        lib.place("chair", coll, pos, yaw + 180.0, scale=CHAIR_SCALE)
