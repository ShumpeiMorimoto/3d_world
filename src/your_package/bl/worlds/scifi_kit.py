import bpy

from your_package.bl import camera, lights
from your_package.bl.grid_layout import Cell, GridBuilder, cell_range, exposed_sides
from your_package.bl.kit_library import KitLibrary
from your_package.bl.world_api import PlayerStart, WorldSetup
from your_package.bl.worlds.scifi_furniture import furniture_library, place_workstations

EXPOSURE = 0.0
HEIGHT = 5.0
WARM = (1.0, 0.9, 0.78)
CYAN = (0.4, 0.85, 1.0)

CORRIDOR = cell_range(0, 5, 0, 0)
ROOM = cell_range(6, 9, -1, 1)
DOORS = {(Cell(5, 0), "E"): "Door_Frame_Square"}

WALLS = ("WallAstra_Straight", "WallAstra_Straight_Divided", "WallBand_Straight")
TOPS = ("TopPlastic_Straight", "TopSimple_Straight", "TopCables_Straight")
FLOORS = ("Platform_Metal", "Platform_DarkPlates", "Platform_CenterPlate")
CEILINGS = ("Platform_Squares", "Platform_X")


def _shell(g: GridBuilder) -> None:
    cells = CORRIDOR | ROOM
    walls = exposed_sides(cells)
    for n, c in enumerate(sorted(cells, key=lambda c: (c.i, c.j))):
        floor = FLOORS[0] if c in CORRIDOR else FLOORS[1 + (c.i + c.j) % 2]
        g.floor(c, floor)
        g.ceiling(c, CEILINGS[n % 2], HEIGHT)
    for n, (c, side) in enumerate(walls):
        g.wall(
            c,
            side,
            (WALLS[n % len(WALLS)], TOPS[n % len(TOPS)]),
            ("BottomSimple_Straight",),
        )
    for (c, side), part in DOORS.items():
        g.door(c, side, part)
    for x, y in g.corner_points(walls):
        g.pillar("Column_Round", x, y)


def _dress_corridor(g: GridBuilder) -> None:
    put = g.lib.place
    for i in range(6):
        x = 4.0 * i
        put("Prop_Light_Wide", g.coll, (x + 0.66, 0.0, HEIGHT), 0.0)
    for i in (1, 3):
        put("Prop_PipeHolder", g.coll, (4.0 * i, -1.35, 0.0), 0.0, collide=True)
    put("Prop_Crate4", g.coll, (2.6, 1.3, 0.56), 15.0, collide=True)
    put("Prop_Crate3", g.coll, (3.5, 1.5, 0.5), 0.0, collide=True)
    put("Prop_Crate3", g.coll, (2.9, 1.3, 1.5), 40.0)
    put("Prop_Barrel_Large", g.coll, (7.5, 1.5, 0.0), 0.0, collide=True)
    put("Prop_Barrel_Large", g.coll, (8.2, 1.3, 0.0), 0.0, collide=True)
    put("Prop_Cable_3", g.coll, (11.0, 0.3, 0.0), 90.0)
    put("Prop_Cable_1", g.coll, (3.5, -0.4, 0.0), 30.0)
    put("Prop_Cable_1", g.coll, (17.0, 0.5, 0.0), 200.0)
    for x in (6.0, 14.0, 18.0):
        put("Prop_Vent_Big", g.coll, (x, 1.7, 4.4), 270.0)
    put("Prop_ItemHolder", g.coll, (12.0, 1.4, 0.0), 270.0)


def _dress_room(g: GridBuilder) -> None:
    put = g.lib.place
    for cx in (24, 28, 32, 36):
        for cy in (-4, 0, 4):
            put("Prop_Light_Wide", g.coll, (cx + 0.66, cy, HEIGHT), 0.0)
    for x, y in ((28.0, -3.5), (28.0, 3.5), (34.0, -3.5), (34.0, 3.5)):
        g.pillar("Column_Pipes", x, y)
    for x in (25.0, 28.0, 31.0, 34.0):
        put("Prop_Computer", g.coll, (x, 5.3, 0.0), 0.0, collide=True)
    put("Platform_Round1", g.coll, (31.0, 0.0, 0.0), 0.0)
    put("Prop_Crate4", g.coll, (36.9, -5.0, 0.56), 0.0, collide=True)
    put("Prop_Crate3", g.coll, (36.9, -3.9, 0.5), 20.0, collide=True)
    put("Prop_Crate3", g.coll, (36.8, -5.0, 1.6), 10.0)
    put("Prop_Barrel_Large", g.coll, (36.9, 3.0, 0.0), 0.0, collide=True)
    put("Prop_Barrel_Large", g.coll, (36.9, 4.0, 0.0), 0.0, collide=True)
    put("Prop_PipeHolder", g.coll, (33.0, -5.2, 0.0), 0.0, collide=True)
    put("Prop_Cable_3", g.coll, (29.0, 1.0, 0.0), 90.0)
    put("Prop_Cable_1", g.coll, (26.0, -2.0, 0.0), 120.0)
    put("Prop_AccessPoint", g.coll, (37.55, 0.0, 0.0), 180.0)
    for y in (-3.0, 3.0):
        put("Prop_Vent_Big", g.coll, (37.6, y, 3.8), 180.0)
    for x in (26.0, 30.0, 34.0):
        put("Prop_Light_Floor", g.coll, (x, -5.5, 0.0), 0.0)


def build() -> WorldSetup:
    lights.set_dark_world()
    coll = bpy.data.collections.new("Kit")
    bpy.context.scene.collection.children.link(coll)
    g = GridBuilder(KitLibrary("quaternius", "modular-scifi-megakit"), coll)
    _shell(g)
    _dress_corridor(g)
    _dress_room(g)
    place_workstations(furniture_library(), coll)
    for i in range(6):
        lights.add_point(f"corridor_{i}", (4.0 * i, 0.0, 4.4), 220.0, WARM, 0.2)
    for cx in (25, 31, 36):
        for cy in (-3.0, 3.0):
            lights.add_point(f"room_{cx}_{cy}", (cx, cy, 4.4), 260.0, WARM, 0.2)
    lights.add_point("core", (31.0, 0.0, 2.5), 200.0, CYAN, 0.3)
    corridor = camera.add_camera("corridor", (-1.0, 0.0, 1.65), (22.0, 0.0, 1.8), 22.0)
    room = camera.add_camera("room", (23.3, 1.8, 1.7), (33.0, -1.5, 1.6), 22.0)
    desks = camera.add_camera("desks", (27.5, 0.0, 1.8), (25.0, -5.0, 0.7), 22.0)
    return WorldSetup(
        cameras={"corridor": corridor, "room": room, "desks": desks},
        start=PlayerStart((-1.0, 0.0, 0.0), (22.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
    )
