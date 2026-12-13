import math
from dataclasses import dataclass, field

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

from .box_uv import apply_box_uv
from .mesh_kit import add_box, add_cylinder, carve, to_object, transform_all
from .village_layout import Plot

WALL_T = 0.4
PARAPET_H = 0.55
PARAPET_T = 0.3
FLOOR_Z = 0.12
SIDE_ROT = {"F": 0.0, "B": 0.0, "L": math.pi / 2, "R": math.pi / 2}
SIDE_N = {"F": (0, 1), "B": (0, -1), "L": (-1, 0), "R": (1, 0)}


@dataclass
class Volume:
    w: float
    d: float
    h: float
    door_x: float | None
    windows: list[tuple[str, float]]
    stair_side: int = 0
    closed_door: bool = False
    shutters: bool = False
    vigas: tuple[str, ...] = ("F", "B")
    found: float = 1.0
    notch: list[tuple[float, float]] = field(default_factory=list)


def _extent(v: Volume, side: str) -> tuple[float, float]:
    return (v.d / 2, v.w) if side in "FB" else (v.w / 2, v.d)


def _side_box(
    bm: bmesh.types.BMesh,
    v: Volume,
    side: str,
    t: float,
    n_off: float,
    z: float,
    size: tuple[float, float, float],
    mat: int = 1,
    swing: float = 0.0,
    bevel: float = 0.0,
) -> None:
    nx, ny = SIDE_N[side]
    half, _ = _extent(v, side)
    off = half + n_off
    if side in "FB":
        tx, ty = 1.0, 0.0
    else:
        tx, ty = 0.0, 1.0
    center = (nx * off + tx * t, ny * off + ty * t, z)
    st, sn, sz = size
    box = (st, sn, sz) if side in "FB" else (sn, st, sz)
    add_box(bm, center, box, (0, 0, swing), mat, bevel)


def _cutters(v: Volume) -> bmesh.types.BMesh:
    c = bmesh.new()
    t = WALL_T
    top = v.h - 0.35
    add_box(c, (0, 0, (FLOOR_Z + top) / 2), (v.w - 2 * t, v.d - 2 * t, top - FLOOR_Z))
    add_box(
        c,
        (0, 0, v.h + 0.5),
        (v.w - 2 * PARAPET_T, v.d - 2 * PARAPET_T, 1.0),
    )
    if v.door_x is not None:
        add_box(
            c,
            (v.door_x, v.d / 2 - t / 2, FLOOR_Z + 1.05),
            (1.1, t + 0.7, 2.1),
        )
    for side, pos in v.windows:
        if side in "FB":
            sy = 1 if side == "F" else -1
            add_box(c, (pos, sy * (v.d / 2 - t / 2), 1.9), (0.65, t + 0.7, 0.9))
        else:
            sx = 1 if side == "R" else -1
            add_box(c, (sx * (v.w / 2 - t / 2), pos, 1.9), (t + 0.7, 0.65, 0.9))
    for x, y in v.notch:
        add_box(c, (x, y, v.h + 0.5), (0.7, 1.1, 1.0))
    return c


def _body(v: Volume, seed: float) -> bmesh.types.BMesh:
    bm = bmesh.new()
    top = v.h + PARAPET_H
    add_box(bm, (0, 0, (top - v.found) / 2), (v.w, v.d, top + v.found))
    cuts = max(2, int(max(v.w, v.d) / 0.8))
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    off = Vector((seed, seed * 0.7, seed * 1.3))
    for vert in bm.verts:
        p = vert.co * 0.35 + off
        lean = 1.0 - 0.025 * max(0.0, vert.co.z) / max(v.h, 1.0)
        vert.co.x = vert.co.x * lean + noise.noise(p) * 0.05
        vert.co.y = vert.co.y * lean + noise.noise(p + Vector((9, 3, 1))) * 0.05
        vert.co.z += noise.noise(p + Vector((4, 7, 2))) * 0.03
    return bm


def _frames(bm: bmesh.types.BMesh, v: Volume, rng: np.random.Generator) -> None:
    if v.door_x is not None:
        x = v.door_x
        _side_box(bm, v, "F", x, 0.1, FLOOR_Z + 2.2, (1.55, 0.3, 0.2))
        for s in (-1, 1):
            _side_box(bm, v, "F", x + s * 0.63, 0.06, FLOOR_Z + 1.1, (0.16, 0.26, 2.2))
        if v.closed_door:
            _side_box(bm, v, "F", x, -0.22, FLOOR_Z + 1.05, (1.08, 0.07, 2.08))
            _side_box(bm, v, "F", x, -0.17, FLOOR_Z + 1.05, (0.08, 0.05, 2.08), 1)
    for side, pos in v.windows:
        _side_box(bm, v, side, pos, 0.04, 2.42, (0.95, 0.2, 0.14))
        _side_box(bm, v, side, pos, 0.07, 1.42, (0.9, 0.24, 0.07))
        _side_box(bm, v, side, pos, -0.2, 1.9, (0.05, 0.05, 0.9))
        _side_box(bm, v, side, pos, -0.2, 1.9, (0.65, 0.05, 0.05))
        if v.shutters:
            for s in (-1, 1):
                swing = SIDE_ROT[side] + s * 1.15
                _side_box(bm, v, side, pos + s * 0.5, 0.2, 1.9, (0.33, 0.04, 0.9), swing=swing)
    for side in v.vigas:
        half, length = _extent(v, side)
        n = max(2, int((length - 1.0) / 0.7))
        nx, ny = SIDE_N[side]
        for i in range(n):
            t = -length / 2 + 0.5 + i * (length - 1.0) / (n - 1)
            reach = half + rng.uniform(0.35, 0.6)
            inner = half - 0.25
            z = v.h - 0.2 + rng.uniform(-0.03, 0.03)
            if side in "FB":
                a, b = (t, ny * inner, z), (t, ny * reach, z)
            else:
                a, b = (nx * inner, t, z), (nx * reach, t, z)
            add_cylinder(bm, a, b, rng.uniform(0.075, 0.1), 10, 1)


def _stairs(bm: bmesh.types.BMesh, v: Volume) -> None:
    sx = v.stair_side
    n = math.ceil(v.h / 0.24)
    step_h, tread = v.h / n, 0.32
    y0 = v.d / 2 - 0.9
    for i in range(n):
        top = step_h * (i + 1)
        add_box(
            bm,
            (sx * (v.w / 2 + 0.5 - 0.02), y0 - i * tread, (top - v.found) / 2),
            (1.04, tread + 0.01, top + v.found),
            mat=0,
            bevel=0.02,
        )


def _ramada(bm: bmesh.types.BMesh, v: Volume, rng: np.random.Generator) -> None:
    assert v.door_x is not None
    span = min(v.w - 1.0, 4.4)
    x0 = float(np.clip(v.door_x, -v.w / 2 + span / 2 + 0.4, v.w / 2 - span / 2 - 0.4))
    y_out, z = v.d / 2 + 2.3, 2.85
    add_cylinder(bm, (x0 - span / 2, v.d / 2 + 0.1, z), (x0 + span / 2, v.d / 2 + 0.1, z), 0.09, 8)
    add_cylinder(bm, (x0 - span / 2 - 0.2, y_out, z), (x0 + span / 2 + 0.2, y_out, z), 0.09, 8)
    for s in (-1, 1):
        px = x0 + s * span / 2
        add_cylinder(bm, (px, y_out, -0.1), (px + rng.uniform(-0.03, 0.03), y_out, z), 0.075, 8)
    for i in range(int(span / 0.55) + 1):
        rx = x0 - span / 2 + i * 0.55
        add_cylinder(bm, (rx, v.d / 2 + 0.1, z + 0.1), (rx, y_out + 0.3, z + 0.1), 0.04, 6)
    for j in range(11):
        ry = v.d / 2 + 0.25 + j * 0.22
        add_cylinder(
            bm,
            (x0 - span / 2 - 0.15, ry, z + 0.17),
            (x0 + span / 2 + 0.15, ry, z + 0.17 + rng.uniform(-0.01, 0.02)),
            0.022,
            5,
        )


def _volume_mesh(
    v: Volume, seed: float, rng: np.random.Generator, ramada: bool
) -> bmesh.types.BMesh:
    cutter = _cutters(v)
    shell = carve(_body(v, seed), cutter, bevel_width=0.05)
    cutter.free()
    _frames(shell, v, rng)
    if v.stair_side:
        _stairs(shell, v)
    if ramada and v.door_x is not None:
        _ramada(shell, v, rng)
    return shell


def _windows(
    rng: np.random.Generator, w: float, d: float, door_x: float | None, stair: int
) -> list[tuple[str, float]]:
    out: list[tuple[str, float]] = []
    for side, length in (("F", w), ("B", w), ("L", d), ("R", d)):
        if side == "R" and stair > 0 or side == "L" and stair < 0:
            continue
        slots = [p for p in np.arange(-length / 2 + 1.0, length / 2 - 0.9, 1.7)]
        rng.shuffle(slots)
        take = int(rng.integers(0, 3)) if side in "FB" else int(rng.integers(0, 2))
        for p in slots[:take]:
            if side == "F" and door_x is not None and abs(p - door_x) < 1.5:
                continue
            out.append((side, float(p)))
    return out


def build_building(
    name: str,
    plot: Plot,
    rng: np.random.Generator,
    materials: list[bpy.types.Material],
    tiles: dict[int, float],
    collection: bpy.types.Collection,
    z0: float,
) -> bpy.types.Object:
    seed = float(rng.uniform(0, 50))
    h = float(rng.choice([3.2, 3.4, 3.6]))
    door_x = float(rng.uniform(-plot.w / 4, plot.w / 4))
    two_storey = plot.w >= 5.8 and plot.d >= 5.4 and rng.random() < 0.5
    stair = int(rng.choice([-1, 1])) if (two_storey or rng.random() < 0.4) and plot.d > 5.0 else 0
    low = Volume(
        plot.w,
        plot.d,
        h,
        door_x,
        _windows(rng, plot.w, plot.d, door_x, stair),
        stair_side=stair,
        closed_door=bool(rng.random() < 0.5),
        shutters=bool(rng.random() < 0.5),
        vigas=("F", "B", "L", "R") if rng.random() < 0.4 else ("F", "B"),
        notch=[(stair * (plot.w / 2 - 0.15), plot.d / 2 - 0.9)] if stair else [],
    )
    bm = _volume_mesh(low, seed, rng, ramada=bool(rng.random() < 0.4))
    if two_storey:
        w2, d2 = plot.w * rng.uniform(0.5, 0.65), plot.d * rng.uniform(0.5, 0.65)
        dx = float(rng.uniform(-1, 1)) * (plot.w - w2) / 2 * 0.6
        dy = -(plot.d - d2) / 2 * rng.uniform(0.2, 0.9)
        up = Volume(
            w2,
            d2,
            3.0,
            float(rng.uniform(-w2 / 4, w2 / 4)) if rng.random() < 0.6 else None,
            _windows(rng, w2, d2, None, 0),
            shutters=low.shutters,
            vigas=("F", "B"),
            found=0.15,
        )
        shell = _volume_mesh(up, seed + 11, rng, ramada=False)
        transform_all(shell, Matrix.Translation((dx, dy, h)))
        mesh = bpy.data.meshes.new("tmp_up")
        shell.to_mesh(mesh)
        shell.free()
        bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    apply_box_uv(bm, tiles, (float(rng.uniform(0, 4)), float(rng.uniform(0, 4))))
    m = Matrix.Translation((plot.x, plot.y, z0)) @ Matrix.Rotation(plot.rot, 4, "Z")
    transform_all(bm, m)
    return to_object(name, bm, materials, collection)
