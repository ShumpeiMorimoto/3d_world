import re
import sys
from collections.abc import Iterable
from pathlib import Path

import bpy
import mathutils

from .assets import templates_collection

CACHE_ROOT = Path(__file__).resolve().parents[3] / ".cache" / "assets"
_SUFFIX = re.compile(r"\.\d{3}$")


class KitMissingError(RuntimeError):
    pass


class KitLibrary:
    def __init__(
        self,
        vendor: str,
        pack: str,
        root_glob: str = "x/*/glTF",
        file_glob: str = "*/*.gltf",
        scale: float = 1.0,
        center_xy: bool = False,
        ground: bool = False,
        unique_materials: bool = False,
    ) -> None:
        self.pack_dir = CACHE_ROOT / vendor / pack
        self.source_note = self.pack_dir / "SOURCE.md"
        self.scale = scale
        self.center_xy = center_xy
        self.ground = ground
        self.unique_materials = unique_materials
        self.gltf_root = next(self.pack_dir.glob(root_glob), None)
        if self.gltf_root is None:
            raise KitMissingError(
                f"kit not found: {self.pack_dir} (download/extract steps: {self.source_note})"
            )
        self._index = {p.stem: p for p in self.gltf_root.glob(file_glob)}
        self._templates: dict[str, bpy.types.Object] = {}
        self._materials: dict[str, bpy.types.Material] = {}
        self._counter = 0

    def names(self) -> list[str]:
        return sorted(self._index)

    def template(self, name: str) -> bpy.types.Object:
        if name not in self._templates:
            self._templates[name] = self._import(name)
        return self._templates[name]

    def size(self, name: str) -> tuple[float, float, float]:
        tpl = self.template(name)
        d = tpl.dimensions
        return (d.x, d.y, d.z)

    def place(
        self,
        name: str,
        collection: bpy.types.Collection,
        location: tuple[float, float, float],
        rot_z_deg: float = 0.0,
        flip_z: bool = False,
        collide: bool = False,
        scale: float = 1.0,
        tilt_deg: tuple[float, float] = (0.0, 0.0),
    ) -> bpy.types.Object:
        tpl = self.template(name)
        obj = tpl.copy()
        self._counter += 1
        obj.name = f"{name}_{self._counter:04d}" + ("-col" if collide else "")
        obj.rotation_mode = "XYZ"
        obj.location = location
        obj.scale = (scale, scale, scale)
        obj.rotation_euler = (
            3.141592653589793 if flip_z else tilt_deg[0] * 0.017453292519943295,
            tilt_deg[1] * 0.017453292519943295,
            rot_z_deg * 0.017453292519943295,
        )
        collection.objects.link(obj)
        return obj

    def material_names(self) -> list[str]:
        return sorted(self._materials)

    def material(self, name: str) -> bpy.types.Material | None:
        return self._materials.get(name)

    def tint_materials(self, names: Iterable[str], factor: tuple[float, float, float]) -> None:
        for name in names:
            mat = self._materials.get(name)
            tree = mat.node_tree if mat is not None else None
            if tree is None:
                continue
            for node in tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    c = node.inputs["Base Color"].default_value
                    node.inputs["Base Color"].default_value = (
                        c[0] * factor[0],
                        c[1] * factor[1],
                        c[2] * factor[2],
                        c[3],
                    )

    def _import(self, name: str) -> bpy.types.Object:
        path = self._index.get(name)
        if path is None:
            raise KitMissingError(
                f"part '{name}' not in kit {self.pack_dir} (see {self.source_note})"
            )
        before = set(bpy.data.objects)
        if path.suffix.lower() == ".fbx":
            bpy.ops.import_scene.fbx(filepath=str(path))
        else:
            bpy.ops.import_scene.gltf(filepath=str(path))
        bpy.context.view_layer.update()
        new = [o for o in bpy.data.objects if o not in before]
        meshes = [o for o in new if o.type == "MESH"]
        for obj in meshes:
            world = obj.matrix_world.copy()
            obj.parent = None
            obj.data.transform(world)
            obj.matrix_world = mathutils.Matrix.Identity(4)
        for obj in new:
            if obj.type != "MESH":
                bpy.data.objects.remove(obj)
        if len(meshes) > 1:
            with bpy.context.temp_override(
                active_object=meshes[0], selected_editable_objects=meshes
            ):
                bpy.ops.object.join()
        tpl = meshes[0]
        self._normalize(tpl)
        if self.unique_materials:
            for slot in tpl.material_slots:
                if slot.material is not None:
                    slot.material.name = f"{name}_{slot.material.name}"
        self._share_materials(tpl)
        for coll in list(tpl.users_collection):
            coll.objects.unlink(tpl)
        templates_collection().objects.link(tpl)
        tpl.name = f"tpl_{name}"
        return tpl

    def _normalize(self, obj: bpy.types.Object) -> None:
        if self.center_xy:
            xs = [v.co.x for v in obj.data.vertices]
            ys = [v.co.y for v in obj.data.vertices]
            shift = mathutils.Matrix.Translation(
                (-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0.0)
            )
            obj.data.transform(shift)
        if self.ground:
            low = min(v.co.z for v in obj.data.vertices)
            obj.data.transform(mathutils.Matrix.Translation((0.0, 0.0, -low)))
        if self.scale != 1.0:
            obj.data.transform(mathutils.Matrix.Scale(self.scale, 4))

    def _share_materials(self, obj: bpy.types.Object) -> None:
        for slot in obj.material_slots:
            mat = slot.material
            if mat is None:
                continue
            base = _SUFFIX.sub("", mat.name)
            known = self._materials.setdefault(base, mat)
            if known is not mat:
                slot.material = known
                if mat.users == 0:
                    bpy.data.materials.remove(mat)
            else:
                mat.name = base
        print(f"[kit] {obj.name}", file=sys.stderr)
