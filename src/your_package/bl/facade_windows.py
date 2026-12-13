import random
from dataclasses import dataclass

from mathutils import Vector

from your_package.bl.facade_grid import Opening
from your_package.bl.facade_layers import (
    FRAME_BACK,
    FRAME_FRONT,
    FRAME_W,
    GLASS,
    MULLION_W,
    SILL_OUT,
    WALL_BACK,
)
from your_package.bl.facade_materials import (
    F_ACCENT,
    F_BLIND0,
    F_BLIND1,
    F_BLIND_DARK,
    F_CURTAIN,
    F_FRAME,
    F_GLASS,
)
from your_package.bl.facade_prims import Shell

FRAME_BEVEL = 0.008
DOOR_HALF = 0.55
INSET = 0.002
BLIND_N = (-0.34, -0.31)
CURTAIN_N = (-0.38, -0.32)
FRAME_N = (FRAME_BACK, FRAME_FRONT)


def cut_opening(cut: Shell, op: Opening) -> None:
    cut.box((op.u0, op.u1), (WALL_BACK - 0.1, 0.2), (op.v0, op.v1), 0)


def mullion_positions(op: Opening) -> list[float]:
    inner0, inner1 = op.u0 + FRAME_W, op.u1 - FRAME_W
    step = (inner1 - inner0) / op.cols
    return [inner0 + step * i for i in range(1, op.cols)]


def frame_grid(
    kit: Shell, op: Opening, mullions: list[float] | None = None, glass: int = F_GLASS
) -> None:
    u0, u1 = op.u0 + INSET, op.u1 - INSET
    v0, v1 = op.v0 + INSET, op.v1 - INSET
    kit.box((u0, u0 + FRAME_W), FRAME_N, (v0, v1), F_FRAME, FRAME_BEVEL)
    kit.box((u1 - FRAME_W, u1), FRAME_N, (v0, v1), F_FRAME, FRAME_BEVEL)
    kit.box((u0, u1), FRAME_N, (v0, v0 + FRAME_W), F_FRAME, FRAME_BEVEL)
    kit.box((u0, u1), FRAME_N, (v1 - FRAME_W, v1), F_FRAME, FRAME_BEVEL)
    for u in mullion_positions(op) if mullions is None else mullions:
        kit.box((u - MULLION_W / 2, u + MULLION_W / 2), FRAME_N, (v0, v1), F_FRAME, FRAME_BEVEL)
    for t in op.transoms:
        kit.box((u0, u1), FRAME_N, (t - MULLION_W / 2, t + MULLION_W / 2), F_FRAME, FRAME_BEVEL)
    kit.box((u0, u1), GLASS, (v0, v1), glass)


def sill(kit: Shell, op: Opening) -> None:
    kit.box(
        (op.u0 - 0.03, op.u1 + 0.03),
        (-0.22, SILL_OUT),
        (op.v0 - 0.07, op.v0),
        0,
        bevel=0.01,
    )


def spandrel_panel(kit: Shell, op: Opening) -> None:
    top = op.v0 + op.parapet
    kit.box((op.u0, op.u1), (FRAME_BACK, -0.02), (op.v0, top), F_ACCENT, bevel=0.01)
    kit.box((op.u0, op.u1), (FRAME_BACK, 0.0), (top, top + 0.05), F_FRAME, bevel=0.008)


@dataclass(frozen=True)
class Dressing:
    kind: str
    mat: int
    amount: float

    @property
    def bright(self) -> bool:
        return self.kind != "none" and self.mat != F_BLIND_DARK


def plan_dressing(rng: random.Random) -> Dressing:
    roll = rng.random()
    if roll < 0.2:
        return Dressing("none", F_BLIND_DARK, 0.0)
    if roll < 0.6:
        return Dressing("blind", F_BLIND_DARK, rng.uniform(0.25, 1.0))
    if roll < 0.85:
        return Dressing(
            "blind", F_BLIND0 if rng.random() < 0.6 else F_BLIND1, rng.uniform(0.2, 0.95)
        )
    return Dressing("curtain", F_CURTAIN, rng.uniform(0.35, 0.6))


def dressing(kit: Shell, op: Opening, look: Dressing) -> None:
    inner = (op.u0 + FRAME_W, op.u1 - FRAME_W)
    top = op.v1 - FRAME_W
    if look.kind == "none":
        return
    if look.kind == "blind":
        drop = look.amount * (top - op.v0 - FRAME_W - op.parapet)
        kit.box(inner, BLIND_N, (top - drop, top), look.mat)
        return
    width = look.amount * (inner[1] - inner[0]) / 2
    kit.box((inner[0], inner[0] + width), CURTAIN_N, (op.v0 + FRAME_W, top), look.mat)
    kit.box((inner[1] - width, inner[1]), CURTAIN_N, (op.v0 + FRAME_W, top), look.mat)


def door_leaf(kit: Shell, center: float, v0: float) -> None:
    half = DOOR_HALF
    kit.box((center - half, center + half), FRAME_N, (v0, v0 + 0.5), F_FRAME, FRAME_BEVEL)
    kit.box((center - half, center + half), FRAME_N, (2.35, 2.45), F_FRAME, FRAME_BEVEL)
    for u in (center - 0.08, center + 0.08):
        for v in (1.05, 1.75):
            kit.bar(Vector((u, 0.13, v)), Vector((u, 0.04, v)), 0.012, F_FRAME)
        kit.bar(Vector((u, 0.04, 1.05)), Vector((u, 0.04, 1.75)), 0.014, F_FRAME)
