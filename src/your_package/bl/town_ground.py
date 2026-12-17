import random

import bmesh
import bpy

from .city_layout import Rect
from .simple_materials import plain_material
from .town_grid import (
    CELL,
    PARK_PATH_X,
    PARK_PATH_Y,
    ROAD_Z,
    WALK_Z,
    X_HALF,
    Y_HALF,
    blocks,
    road_rects,
)

COLORS = {
    "pave_a": (232, 218, 200),
    "pave_b": (244, 232, 214),
    "pave_c": (220, 205, 186),
    "strip": (210, 192, 170),
    "yard": (196, 184, 170),
    "joint": (150, 138, 126),
    "curb": (250, 246, 238),
    "lawn_a": (110, 190, 140),
    "lawn_b": (98, 176, 128),
    "road": (80, 84, 102),
    "outer": (150, 156, 180),
}
SLOTS = tuple(COLORS)
INSET = 0.04


def _linear(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _materials() -> dict[str, bpy.types.Material]:
    return {
        k: plain_material(f"town_{k}", (_linear(r), _linear(g), _linear(b)), roughness=0.95)
        for k, (r, g, b) in COLORS.items()
    }


def _quad(bm: bmesh.types.BMesh, pts: list[tuple[float, float, float]], mat: int) -> None:
    face = bm.faces.new([bm.verts.new(p) for p in pts])
    face.material_index = mat


def _in(rects: list[Rect], x: float, y: float) -> bool:
    return any(r.x0 < x < r.x1 and r.y0 < y < r.y1 for r in rects)


def _object(name: str, bm: bmesh.types.BMesh, mats: dict[str, bpy.types.Material]) -> None:
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    for k in SLOTS:
        mesh.materials.append(mats[k])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)


def _slab_cells(bm: bmesh.types.BMesh, rng: random.Random, roads: list[Rect]) -> None:
    park = next(b.rect for b in blocks() if b.park)
    paths = [
        Rect(PARK_PATH_X[0], park.y0, PARK_PATH_X[1], park.y1),
        Rect(park.x0, PARK_PATH_Y[0], park.x1, PARK_PATH_Y[1]),
    ]
    yards = [b.rect for b in blocks() if not b.park]
    nx, ny = int((X_HALF + 4) // CELL), int((Y_HALF + 4) // CELL)
    z = WALK_Z
    pave = [SLOTS.index(k) for k in ("pave_a", "pave_b", "pave_c")]
    for i in range(-nx, nx):
        for j in range(-ny, ny):
            x0, y0 = i * CELL, j * CELL
            cx, cy = x0 + CELL / 2, y0 + CELL / 2
            if _in(roads, cx, cy):
                continue
            if _in([park], cx, cy) and not _in(paths, cx, cy):
                patch = (int(cx // 8) * 7 + int(cy // 8) * 13) % 3
                m = SLOTS.index("lawn_a" if patch else "lawn_b")
                _quad(
                    bm,
                    [
                        (x0, y0, z - 0.06),
                        (x0 + CELL, y0, z - 0.06),
                        (x0 + CELL, y0 + CELL, z - 0.06),
                        (x0, y0 + CELL, z - 0.06),
                    ],
                    m,
                )
                continue
            m = (
                SLOTS.index("yard")
                if _in(yards, cx, cy) and rng.random() < 0.5
                else rng.choice(pave)
            )
            base = SLOTS.index("joint")
            low = WALK_Z - 0.08
            _quad(
                bm,
                [
                    (x0, y0, low),
                    (x0 + CELL, y0, low),
                    (x0 + CELL, y0 + CELL, low),
                    (x0, y0 + CELL, low),
                ],
                base,
            )
            a, b = x0 + INSET, y0 + INSET
            c, d = x0 + CELL - INSET, y0 + CELL - INSET
            _quad(bm, [(a, b, z), (c, b, z), (c, d, z), (a, d, z)], m)
            _curb_faces(bm, roads, cx, cy, x0, y0)


def _near_road(roads: list[Rect], cx: float, cy: float) -> bool:
    return any(
        _in(roads, cx + dx * CELL, cy + dy * CELL) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
    )


def _curb_faces(
    bm: bmesh.types.BMesh, roads: list[Rect], cx: float, cy: float, x0: float, y0: float
) -> None:
    mat = SLOTS.index("curb")
    lo, hi = ROAD_Z, WALK_Z
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if not _in(roads, cx + dx * CELL, cy + dy * CELL):
            continue
        if dx:
            x = x0 + (CELL if dx > 0 else 0.0)
            pts = [(x, y0, lo), (x, y0 + CELL, lo), (x, y0 + CELL, hi), (x, y0, hi)]
        else:
            y = y0 + (CELL if dy > 0 else 0.0)
            pts = [(x0, y, lo), (x0 + CELL, y, lo), (x0 + CELL, y, hi), (x0, y, hi)]
        flip = dx < 0 or dy > 0
        _quad(bm, pts[::-1] if flip else pts, mat)


def _plane(bm: bmesh.types.BMesh, r: Rect, z: float, mat: str) -> None:
    _quad(
        bm, [(r.x0, r.y0, z), (r.x1, r.y0, z), (r.x1, r.y1, z), (r.x0, r.y1, z)], SLOTS.index(mat)
    )


def build_ground(seed: int) -> None:
    rng = random.Random(seed)
    mats = _materials()
    roads = road_rects()
    bm = bmesh.new()
    _slab_cells(bm, rng, roads)
    _object("Sidewalk-col", bm, mats)
    bm = bmesh.new()
    for r in roads:
        _plane(bm, r, ROAD_Z - 0.03, "road")
    _object("Roadbed-col", bm, mats)
    bm = bmesh.new()
    _plane(bm, Rect(-400, -400, 400, 400), -0.05, "outer")
    _object("OuterGround-col", bm, mats)
