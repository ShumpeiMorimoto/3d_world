import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import bmesh
import bpy

from .footprint import Box, distance
from .mesh_kit import add_box, to_object
from .settlement_layout import Placed
from .simple_materials import plain_material

PALETTE = (
    ((0.5, 0.08, 0.05), (0.9, 0.78, 0.55)),
    ((0.06, 0.1, 0.38), (0.9, 0.58, 0.15)),
    ((0.08, 0.32, 0.16), (0.92, 0.82, 0.6)),
    ((0.72, 0.38, 0.06), (0.3, 0.12, 0.06)),
)
AWNING_W, AWNING_D, AWNING_Z0, AWNING_Z1 = 3.2, 1.9, 2.75, 2.2
RUG_W, RUG_D = 1.5, 2.3


@dataclass(frozen=True)
class Cloth:
    kind: str
    x: float
    y: float
    face_deg: float
    color: int


def plan_cloth(
    rng: random.Random,
    placed: Sequence[Placed],
    stalls: Sequence[tuple[float, float, float]],
    boxes: Sequence[Box],
    awning_share: float = 0.65,
) -> list[Cloth]:
    out: list[Cloth] = []
    for b in placed:
        fx, fy = math.cos(math.radians(b.face_deg)), math.sin(math.radians(b.face_deg))
        if rng.random() < awning_share and b.box.w > 5.5:
            d = b.box.d / 2 + 0.05
            out.append(
                Cloth("awning", b.box.x + fx * d, b.box.y + fy * d, b.face_deg, rng.randrange(4))
            )
        if rng.random() < 0.4:
            d = b.box.d / 2 + 1.5
            lat = rng.choice((-1.0, 1.0)) * rng.uniform(2.0, 2.8)
            out.append(
                Cloth(
                    "rug",
                    b.box.x + fx * d - fy * lat,
                    b.box.y + fy * d + fx * lat,
                    b.face_deg,
                    rng.randrange(4),
                )
            )
    for x, y, face in stalls:
        fx, fy = math.cos(math.radians(face)), math.sin(math.radians(face))
        out.append(Cloth("rug", x + fx * 2.2, y + fy * 2.2, face, rng.randrange(4)))
    return [c for c in out if c.kind == "awning" or all(distance(c.x, c.y, b) > 0.3 for b in boxes)]


def _mesh(kind: str, color: int, coll: bpy.types.Collection) -> bpy.types.Object:
    body, stripe = PALETTE[color]
    mats = [
        plain_material(f"cloth_{kind}_{color}", body, 0.9),
        plain_material(f"cloth_{kind}_{color}_s", stripe, 0.9),
        plain_material("cloth_pole", (0.35, 0.22, 0.12), 0.9),
    ]
    bm = bmesh.new()
    if kind == "rug":
        add_box(bm, (0, 0, 0.025), (RUG_W, RUG_D, 0.05), mat=0)
        for sx in (-0.45, 0.45):
            add_box(bm, (sx, 0, 0.055), (0.22, RUG_D * 0.94, 0.02), mat=1)
    else:
        tilt = -math.atan((AWNING_Z0 - AWNING_Z1) / AWNING_D)
        length = math.hypot(AWNING_D, AWNING_Z0 - AWNING_Z1)
        mid = (0.0, AWNING_D / 2, (AWNING_Z0 + AWNING_Z1) / 2)
        add_box(bm, mid, (AWNING_W, length, 0.1), (tilt, 0, 0), mat=0)
        add_box(bm, (0.0, AWNING_D, AWNING_Z1 - 0.15), (AWNING_W, 0.08, 0.34), mat=1)
        for i in range(-2, 3):
            if i % 2 == 0:
                continue
            add_box(bm, (i * 0.7, mid[1], mid[2] + 0.04), (0.38, length, 0.05), (tilt, 0, 0), mat=1)
        for sx in (-1.5, 1.5):
            add_box(bm, (sx, AWNING_D - 0.1, AWNING_Z1 / 2), (0.1, 0.1, AWNING_Z1), mat=2)
    obj = to_object(f"tpl_{kind}_{color}", bm, mats, coll)
    return obj


def build_cloths(
    cloths: Sequence[Cloth], coll: bpy.types.Collection, ground_z: Callable[[float, float], float]
) -> None:
    tpl: dict[tuple[str, int], bpy.types.Object] = {}
    for c in cloths:
        key = (c.kind, c.color)
        if key not in tpl:
            t = _mesh(c.kind, c.color, coll)
            coll.objects.unlink(t)
            tpl[key] = t
        obj = tpl[key].copy()
        z = ground_z(c.x, c.y) - (0.04 if c.kind == "rug" else 0.0)
        obj.location = (c.x, c.y, z)
        obj.rotation_euler = (0.0, 0.0, math.radians(c.face_deg - 90.0))
        coll.objects.link(obj)
