from mathutils import Vector

from your_package.bl.facade_grid import Opening
from your_package.bl.facade_layers import (
    ALCOVE_DEPTH,
    CANOPY_OUT,
    FRAME_W,
    MULLION_W,
    SIGN_BAND,
    WALL_BACK,
)
from your_package.bl.facade_materials import F_ACCENT, F_FRAME, F_GLASS_SHOP, F_WALL
from your_package.bl.facade_prims import Shell

BEVEL = 0.008
DOOR_N = (-ALCOVE_DEPTH - 0.1, -ALCOVE_DEPTH)
GLASS_N = (-ALCOVE_DEPTH - 0.07, -ALCOVE_DEPTH - 0.05)
LEAF_W = 0.9
TRANSOM_V = 2.35
KICK_H = 0.18


def alcove(kit: Shell, op: Opening) -> None:
    for u in ((op.u0 - 0.1, op.u0), (op.u1, op.u1 + 0.1)):
        kit.box(u, (-ALCOVE_DEPTH, WALL_BACK), (0.0, SIGN_BAND[0]), F_WALL)
    kit.box((op.u0, op.u1), (-ALCOVE_DEPTH, WALL_BACK), (SIGN_BAND[0] - 0.05, SIGN_BAND[0]), F_WALL)
    kit.box((op.u0, op.u1), (-ALCOVE_DEPTH, 0.0), (0.0, 0.02), F_ACCENT)


def door_assembly(kit: Shell, op: Opening) -> None:
    c = (op.u0 + op.u1) / 2
    top = SIGN_BAND[0]
    kit.box((op.u0, op.u1), GLASS_N, (0.0, top), F_GLASS_SHOP)
    for u0, u1 in ((op.u0, op.u0 + FRAME_W), (op.u1 - FRAME_W, op.u1)):
        kit.box((u0, u1), DOOR_N, (0.0, top), F_FRAME, BEVEL)
    kit.box((op.u0, op.u1), DOOR_N, (top - FRAME_W, top), F_FRAME, BEVEL)
    kit.box((op.u0, op.u1), DOOR_N, (0.0, FRAME_W), F_FRAME, BEVEL)
    kit.box((op.u0, op.u1), DOOR_N, (TRANSOM_V - 0.04, TRANSOM_V + 0.04), F_FRAME, BEVEL)
    for u in (c - LEAF_W, c, c + LEAF_W):
        kit.box((u - MULLION_W / 2, u + MULLION_W / 2), DOOR_N, (0.0, top), F_FRAME, BEVEL)
    for lo, hi in ((c - LEAF_W, c), (c, c + LEAF_W)):
        kit.box((lo, hi), DOOR_N, (0.0, KICK_H), F_FRAME, BEVEL)
        kit.box((lo, hi), DOOR_N, (TRANSOM_V - 0.12, TRANSOM_V), F_FRAME, BEVEL)
    for u in (c - 0.1, c + 0.1):
        for v in (0.95, 1.65):
            kit.bar(
                Vector((u, ALCOVE_DEPTH + 0.1, v)),
                Vector((u, ALCOVE_DEPTH - 0.05, v)),
                0.012,
                F_FRAME,
            )
        kit.bar(
            Vector((u, ALCOVE_DEPTH - 0.05, 0.95)),
            Vector((u, ALCOVE_DEPTH - 0.05, 1.65)),
            0.014,
            F_FRAME,
        )


def canopy(kit: Shell, op: Opening) -> None:
    kit.box(
        (op.u0 - 0.25, op.u1 + 0.25),
        (-0.05, CANOPY_OUT),
        (SIGN_BAND[0] + 0.05, SIGN_BAND[0] + 0.17),
        F_FRAME,
        bevel=0.012,
    )
