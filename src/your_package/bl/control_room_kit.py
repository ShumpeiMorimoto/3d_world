import bpy

from .interior_kit import Mats, Part

X0 = 28.0
X1 = 50.0
HW = 9.0
RH = 6.5
T = 0.5
CONSOLE_ROWS = ((35.0, 0.2), (42.5, 0.4))
CONSOLE_Y = (-5.6, -2.8, 2.8, 5.6)


def _shell(m: Mats, coll: bpy.types.Collection, corridor_len: float, corridor_h: float) -> None:
    walls = Part("RoomWalls-col", [m.wall], {0: 2.0})
    xm = (X0 + X1 + T) / 2
    for s in (-1, 1):
        walls.box((xm, s * (HW + T / 2), 3.25), (X1 + T - X0, T, RH + 0.8))
        walls.box((X0 + T / 2, s * (1.3 + (HW - 1.3) / 2), 3.25), (T, HW - 1.3, RH + 0.8))
    walls.box((X0 + T / 2, 0, 4.9), (T, 2.6, 3.8))
    walls.box((X1 + T / 2, 0, 3.25), (T, 2 * HW, RH + 0.8))
    walls.finish(coll)

    ceil = Part("Ceiling-col", [m.wall], {0: 2.0})
    ceil.box((corridor_len / 2, 0, corridor_h + 0.15), (corridor_len, 3.8, 0.3))
    ceil.box(((X0 + X1) / 2, 0, RH + 0.15), (X1 - X0 + T, 2 * HW, 0.3))
    ceil.finish(coll)

    floor = Part("RoomFloor-col", [m.floor, m.dark], {0: 1.0, 1: 1.0})
    floor.box(((X0 + X1) / 2 + 0.25, 0, -0.15), (X1 - X0 + T, 2 * HW + 0.2, 0.3))
    floor.box((33.0, 0, 0.1), (2 * 0.0 + 2.0, 2 * HW - 1.0, 0.2))
    floor.box((44.5, 0, 0.1), (11.0, 2 * HW - 1.0, 0.2))
    floor.box((44.5, 0, 0.3), (11.0, 2 * HW - 1.0, 0.2))
    floor.finish(coll)


def _wall_detail(m: Mats, coll: bpy.types.Collection) -> None:
    p = Part("RoomWallDetail", [m.dark, m.panel, m.cyan, m.yellow], {0: 1.0, 1: 1.5})
    for s in (-1, 1):
        for i in range(8):
            x = 31.0 + 3.0 * i
            p.box((x, s * (HW - 0.1), 3.25), (0.35, 0.2, RH), 0, bevel=0.02)
            p.box((x + 1.5, s * (HW - 0.04), 2.0), (2.5, 0.08, 2.6), 1, bevel=0.02)
        p.box(((X0 + X1) / 2 + 0.5, s * (HW - 0.03), 4.5), (X1 - X0 - 1.0, 0.03, 0.08), 2)
        p.box(((X0 + X1) / 2 + 0.5, s * (HW - 0.03), 0.2), (X1 - X0 - 1.0, 0.03, 0.06), 2)
    p.box((X0 + 0.05, 5.0, 3.0), (0.1, 6.0, 0.2), 3)
    p.box((X0 + 0.05, -5.0, 3.0), (0.1, 6.0, 0.2), 3)
    p.finish(coll)


def _screens(m: Mats, coll: bpy.types.Collection) -> None:
    f = Part("ScreenFrames", [m.dark])
    s = Part("ScreenPanes", [m.scr_cyan, m.scr_blue, m.scr_amber, m.scr_white])
    kinds = (0, 1, 0, 2, 1)
    for k, y in enumerate((-6.6, -3.3, 0.0, 3.3, 6.6)):
        f.box((X1 - 0.05, y, 3.5), (0.1, 3.3, 2.3), 0, bevel=0.03)
        s.box((X1 - 0.12, y, 3.5), (0.04, 3.0, 2.0), kinds[k])
        for j in range(3):
            s.box((X1 - 0.15, y, 2.8 + j * 0.7), (0.02, 2.6, 0.04), 3)
    f.finish(coll)
    s.finish(coll)


def _consoles(m: Mats, coll: bpy.types.Collection) -> None:
    c = Part("Consoles-col", [m.dark, m.panel, m.black], {0: 1.0, 1: 1.5})
    s = Part("ConsoleScreens", [m.scr_cyan, m.scr_amber, m.green, m.scr_white])
    chairs = Part("Chairs", [m.black, m.dark])
    for x, z0 in CONSOLE_ROWS:
        for k, y in enumerate(CONSOLE_Y):
            c.box((x, y, z0 + 0.4), (0.9, 1.9, 0.8), 0, bevel=0.02)
            c.box((x - 0.12, y, z0 + 0.86), (0.95, 1.9, 0.06), 1, (0.0, 0.28, 0.0), 0.01)
            for j in (-0.62, 0.0, 0.62):
                c.box((x + 0.38, y + j, z0 + 1.25), (0.07, 0.58, 0.42), 2, (0.0, -0.3, 0.0), 0.01)
                s.box(
                    (x + 0.31, y + j, z0 + 1.25),
                    (0.012, 0.52, 0.36),
                    (k + int(j * 3)) % 2,
                    (0.0, -0.3, 0.0),
                )
            for j in range(6):
                s.box(
                    (x - 0.2, y - 0.5 + j * 0.2, z0 + 0.92), (0.1, 0.14, 0.02), 3, (0.0, 0.28, 0.0)
                )
            chairs.cyl((x - 1.2, y, z0 + 0.04), (x - 1.2, y, z0 + 0.45), 0.03, 0, 8)
            chairs.cyl((x - 1.2, y, z0), (x - 1.2, y, z0 + 0.05), 0.3, 0, 10)
            chairs.box((x - 1.2, y, z0 + 0.5), (0.5, 0.5, 0.08), 0, bevel=0.02)
            chairs.box((x - 1.45, y, z0 + 0.85), (0.08, 0.5, 0.6), 0, bevel=0.02)
    c.finish(coll)
    s.finish(coll)
    chairs.finish(coll)


def _pillars_and_center(m: Mats, coll: bpy.types.Collection) -> None:
    p = Part("Pillars-col", [m.wall, m.dark], {0: 2.0})
    glow = Part("PillarGlow", [m.cyan])
    for px in (32.5, 38.5, 46.0):
        for sy in (-1, 1):
            y = sy * 7.4
            p.cyl((px, y, -0.3), (px, y, RH), 0.42, 0, 16)
            p.cyl((px, y, 0.0), (px, y, 0.3), 0.5, 1, 16)
            p.cyl((px, y, RH - 0.5), (px, y, RH), 0.5, 1, 16)
            for z in (1.2, 5.0):
                glow.cyl((px, y, z), (px, y, z + 0.06), 0.43, 0, 16)
    p.cyl((46.5, 0, 0.4), (46.5, 0, 0.8), 1.5, 1, 24)
    p.cyl((46.5, 0, 0.8), (46.5, 0, 1.0), 0.5, 1, 16)
    glow.cyl((46.5, 0, 0.8), (46.5, 0, 0.84), 1.52, 0, 24)
    glow.cyl((46.5, 0, 1.0), (46.5, 0, 3.4), 0.18, 0, 12)
    p.finish(coll)
    glow.finish(coll)


def _ceiling_kit(m: Mats, coll: bpy.types.Collection) -> None:
    b = Part("RoomCeilingKit", [m.dark, m.white, m.pipe], {0: 1.0})
    for x in (30.0, 34.5, 39.0, 43.5, 48.0):
        b.box((x, 0, 6.2), (0.45, 2 * HW - 0.2, 0.6), 0, bevel=0.03)
    for x in (32.25, 36.75, 41.25, 45.75):
        for y in (-4.5, 0.0, 4.5):
            b.cyl((x, y, 6.44), (x, y, 6.5), 0.6, 1, 20)
    for y in (-8.0, 8.0):
        b.cyl((X0 + 0.5, y, 5.7), (X1 - 0.5, y, 5.7), 0.12, 2, 12)
    b.finish(coll)


def build_control_room(
    m: Mats, coll: bpy.types.Collection, corridor_len: float, corridor_h: float
) -> None:
    _shell(m, coll, corridor_len, corridor_h)
    _wall_detail(m, coll)
    _screens(m, coll)
    _consoles(m, coll)
    _pillars_and_center(m, coll)
    _ceiling_kit(m, coll)
    glow = Part("RoomFloorGlow", [m.cyan])
    glow.box((29.0, 0, 0.004), (0.08, 2.6, 0.01))
    glow.box((32.0, 0, 0.204), (0.05, 2 * HW - 1.0, 0.012))
    glow.box((39.0, 0, 0.404), (0.05, 2 * HW - 1.0, 0.012))
    glow.finish(coll)
