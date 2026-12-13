import bpy

from .interior_kit import Mats, Part

L = 28.0
W = 3.2
H = 3.2
PITCH = 2.8
N = 10
T = 0.3
DOORS = ((2, -1), (4, 1), (6, -1), (8, 1))


def _shell(m: Mats, coll: bpy.types.Collection) -> None:
    walls = Part("CorridorWalls-col", [m.wall], {0: 2.0})
    for s in (-1, 1):
        walls.box((L / 2, s * (W / 2 + T / 2), 1.6), (L, T, 3.8))
    walls.box((-T / 2, 0, 1.6), (T, W + 2 * T, 3.8))
    walls.finish(coll)

    floor = Part("Floor-col", [m.floor, m.dark], {0: 1.0, 1: 1.0})
    for s in (-1, 1):
        floor.box((L / 2, s * 1.1, -T / 2), (L, 1.0, T))
    floor.box((L / 2, 0, -0.2), (L, 1.2, 0.2), 1)
    floor.finish(coll)

    grating = Part("Grating-col", [m.pipe], {0: 1.0})
    for s in (-1, 1):
        grating.box((L / 2, s * 0.57, -0.025), (L, 0.07, 0.05))
    for i in range(int((L - 0.4) / 0.12)):
        grating.box((0.2 + i * 0.12, 0, -0.03), (0.035, 1.1, 0.05))
    grating.finish(coll)


def _panels(m: Mats, coll: bpy.types.Collection) -> None:
    p = Part("CorridorPanels", [m.panel, m.dark], {0: 1.5, 1: 1.0})
    glow = Part("CorridorGlow", [m.cyan, m.white, m.green, m.red, m.amber])
    doors = {(i, s) for i, s in DOORS}
    for s in (-1, 1):
        y = s * (W / 2)
        for i in range(N):
            cx = PITCH * (i + 0.5)
            if (i, s) not in doors:
                p.box((cx, y - s * 0.01, 1.55), (2.1, 0.08, 1.4), 0, bevel=0.02)
                p.box((cx, y - s * 0.02, 0.3), (2.4, 0.05, 0.55), 1)
        for i in range(N + 1):
            p.box((PITCH * i, y - s * 0.07, 1.6), (0.2, 0.14, 3.2), 1, bevel=0.02)
        p.box((L / 2, y - s * 0.02, 2.62), (L, 0.04, 0.08), 1)
        p.box((L / 2, y - s * 0.02, 0.62), (L, 0.04, 0.05), 1)
        glow.box((L / 2, y - s * 0.03, 0.14), (L - 0.3, 0.03, 0.05), 0)
    for i in range(N):
        cx = PITCH * (i + 0.5)
        glow.box((cx, 0, H - 0.03), (1.5, 0.34, 0.04), 1)
    p.finish(coll)
    glow.finish(coll)


def _doors(m: Mats, coll: bpy.types.Collection) -> None:
    d = Part("DoorFrames-col", [m.dark, m.black, m.yellow])
    glow = Part("DoorGlow", [m.green, m.red, m.cyan])
    for k, (i, s) in enumerate(DOORS):
        cx, y = PITCH * (i + 0.5), s * (W / 2)
        for sx in (-1, 1):
            d.box((cx + sx * 0.64, y - s * 0.07, 1.3), (0.16, 0.14, 2.6), 0, bevel=0.02)
        d.box((cx, y - s * 0.07, 2.65), (1.5, 0.14, 0.16), 0, bevel=0.02)
        d.box((cx, y - s * 0.035, 1.25), (1.1, 0.07, 2.45), 1, bevel=0.01)
        d.box((cx, y - s * 0.035, 0.12), (1.1, 0.075, 0.1), 2)
        glow.box((cx, y - s * 0.08, 2.9), (0.4, 0.03, 0.08), k % 2)
        glow.box((cx, y - s * 0.075, 1.3), (0.03, 0.02, 2.0), 2)
    d.box((28.25, -1.42, 1.45), (0.9, 0.25, 2.95), 0, bevel=0.03)
    d.box((28.25, 1.42, 1.45), (0.9, 0.25, 2.95), 0, bevel=0.03)
    d.box((28.25, 0, 3.05), (0.9, 3.1, 0.3), 0, bevel=0.03)
    for sy in (-1, 1):
        d.box((28.25, sy * 1.42, 1.0), (0.92, 0.27, 0.12), 2)
    d.cyl((0.02, 0, 1.4), (0.14, 0, 1.4), 1.2, 1, 28)
    d.finish(coll)
    glow.cyl((0.14, 0, 1.4), (0.16, 0, 1.4), 1.25, 0, 28)
    glow.cyl((0.13, 0, 1.4), (0.17, 0, 1.4), 0.2, 1, 16)
    glow.finish(coll)


def _ceiling(m: Mats, coll: bpy.types.Collection) -> None:
    c = Part("CeilingKit", [m.pipe, m.red, m.yellow, m.black, m.dark], {0: 1.0, 4: 1.0})
    for y, z, r, mat in ((-1.1, 2.95, 0.08, 0), (-1.35, 2.75, 0.045, 1), (1.15, 2.9, 0.1, 2)):
        c.cyl((0.2, y, z), (L - 0.2, y, z), r, mat, 12)
        for i in range(N + 1):
            x = min(max(PITCH * i, 0.3), L - 0.3)
            c.cyl((x - 0.05, y, z), (x + 0.05, y, z), r * 1.5, 0, 12)
            c.box((x + 0.7, y, z + r + 0.02), (0.06, 0.3, 0.04), 4)
            c.box((x + 0.7, y, z + r + 0.12), (0.04, 0.04, 0.2), 4)
    c.box((L / 2, 0.65, 3.05), (L - 0.4, 0.5, 0.03), 4)
    for sy in (-1, 1):
        c.box((L / 2, 0.65 + sy * 0.25, 3.1), (L - 0.4, 0.03, 0.1), 4)
    for k, off in enumerate((-0.18, -0.09, 0.0, 0.08, 0.17)):
        for i in range(N):
            x0 = PITCH * i + 0.25 + 0.05 * k
            c.cyl((x0, 0.65 + off, 3.08), (x0 + PITCH - 0.4, 0.65 + off, 3.08), 0.02, 3, 6)
    for i in range(0, N * 2):
        c.box((0.7 + i * 1.4, 0.65, 2.97), (0.05, 0.62, 0.05), 4)
    for vx in (4.2, 15.4):
        c.box((vx, -0.1, 3.16), (0.8, 0.5, 0.04), 4)
        for j in range(5):
            c.box((vx, -0.3 + j * 0.1, 3.14), (0.7, 0.03, 0.04), 3)
    c.finish(coll)


def build_corridor(m: Mats, coll: bpy.types.Collection) -> None:
    _shell(m, coll)
    _panels(m, coll)
    _doors(m, coll)
    _ceiling(m, coll)
