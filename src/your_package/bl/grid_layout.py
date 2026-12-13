from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import bpy

from .kit_library import KitLibrary

SIDE_ROT = {"W": 0.0, "S": 90.0, "E": 180.0, "N": 270.0}
SIDE_STEP = {"W": (-1, 0), "S": (0, -1), "E": (1, 0), "N": (0, 1)}


@dataclass(frozen=True)
class Cell:
    i: int
    j: int


def cell_range(i0: int, i1: int, j0: int, j1: int) -> set[Cell]:
    return {Cell(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)}


def exposed_sides(cells: set[Cell]) -> list[tuple[Cell, str]]:
    out = []
    for c in sorted(cells, key=lambda c: (c.i, c.j)):
        for side, (di, dj) in SIDE_STEP.items():
            if Cell(c.i + di, c.j + dj) not in cells:
                out.append((c, side))
    return out


class GridBuilder:
    def __init__(self, lib: KitLibrary, coll: bpy.types.Collection, cell: float = 4.0) -> None:
        self.lib = lib
        self.coll = coll
        self.cell = cell

    def center(self, c: Cell) -> tuple[float, float]:
        return (c.i * self.cell, c.j * self.cell)

    def boundary_mid(self, c: Cell, side: str) -> tuple[float, float]:
        cx, cy = self.center(c)
        di, dj = SIDE_STEP[side]
        return (cx + di * self.cell / 2, cy + dj * self.cell / 2)

    def floor(self, c: Cell, part: str, z: float = 0.0, rot: float = 0.0) -> None:
        x, y = self.center(c)
        self.lib.place(part, self.coll, (x, y, z), rot, collide=True)

    def ceiling(self, c: Cell, part: str, height: float, rot: float = 0.0) -> None:
        x, y = self.center(c)
        self.lib.place(part, self.coll, (x, y, height), rot, flip_z=True)

    def wall(
        self,
        c: Cell,
        side: str,
        solid: Sequence[str],
        trim: Sequence[str] = (),
    ) -> None:
        x, y = self.center(c)
        rot = SIDE_ROT[side]
        for part in solid:
            self.lib.place(part, self.coll, (x, y, 0.0), rot, collide=True)
        for part in trim:
            self.lib.place(part, self.coll, (x, y, 0.0), rot)

    def door(self, c: Cell, side: str, part: str) -> None:
        x, y = self.boundary_mid(c, side)
        rot = 90.0 if side in ("W", "E") else 0.0
        self.lib.place(part, self.coll, (x, y, 0.0), rot, collide=True)

    def corner_points(self, walls: Iterable[tuple[Cell, str]]) -> list[tuple[float, float]]:
        half = self.cell / 2
        horiz: set[tuple[float, float]] = set()
        vert: set[tuple[float, float]] = set()
        for c, side in walls:
            x, y = self.boundary_mid(c, side)
            if side in ("W", "E"):
                vert |= {(x, y - half), (x, y + half)}
            else:
                horiz |= {(x - half, y), (x + half, y)}
        return sorted(horiz & vert)

    def pillar(self, part: str, x: float, y: float, rot: float = 0.0) -> None:
        self.lib.place(part, self.coll, (x, y, 0.0), rot, collide=True)
