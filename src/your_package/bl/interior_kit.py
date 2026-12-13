from dataclasses import dataclass

import bmesh
import bpy

from .mesh_kit import Vec3, add_box, add_cylinder, to_object


class Part:
    def __init__(
        self, name: str, materials: list[bpy.types.Material], tiles: dict[int, float] | None = None
    ) -> None:
        self.name = name
        self.materials = materials
        self.tiles = tiles or {}
        self.bm = bmesh.new()

    def box(
        self,
        center: Vec3,
        size: Vec3,
        mat: int = 0,
        rot: Vec3 = (0.0, 0.0, 0.0),
        bevel: float = 0.0,
    ) -> None:
        add_box(self.bm, center, size, rot, mat, bevel)

    def cyl(self, a: Vec3, b: Vec3, radius: float, mat: int = 0, segments: int = 12) -> None:
        add_cylinder(self.bm, a, b, radius, segments, mat)

    def finish(self, collection: bpy.types.Collection) -> bpy.types.Object:
        return to_object(self.name, self.bm, self.materials, collection, self.tiles)


@dataclass
class Mats:
    wall: bpy.types.Material
    floor: bpy.types.Material
    panel: bpy.types.Material
    dark: bpy.types.Material
    pipe: bpy.types.Material
    red: bpy.types.Material
    yellow: bpy.types.Material
    black: bpy.types.Material
    cyan: bpy.types.Material
    white: bpy.types.Material
    amber: bpy.types.Material
    green: bpy.types.Material
    blue: bpy.types.Material
    scr_cyan: bpy.types.Material
    scr_blue: bpy.types.Material
    scr_amber: bpy.types.Material
    scr_white: bpy.types.Material
