from collections.abc import Callable
from pathlib import Path

import bpy
import mathutils

from .assets import templates_collection
from .kit_library import CACHE_ROOT
from .person import CHAR_FRONT, Person

CHAR_DIR = CACHE_ROOT / "kenney" / "mini-characters" / "x" / "Models" / "GLB format"


class CharLibrary:
    def __init__(self) -> None:
        self._templates: dict[tuple[str, str, int], bpy.types.Object] = {}
        self._counter = 0

    def template(self, name: str, action: str, frame: int) -> bpy.types.Object:
        key = (name, action, frame)
        if key not in self._templates:
            self._templates[key] = _import_posed(CHAR_DIR / f"{name}.glb", action, frame)
        return self._templates[key]

    def place(
        self,
        name: str,
        action: str,
        frame: int,
        collection: bpy.types.Collection,
        location: tuple[float, float, float],
        rot_z_deg: float,
        scale: float,
    ) -> bpy.types.Object:
        obj = self.template(name, action, frame).copy()
        self._counter += 1
        obj.name = f"{name}_{self._counter:03d}"
        obj.location = location
        obj.scale = (scale, scale, scale)
        obj.rotation_euler = (0.0, 0.0, rot_z_deg * 0.017453292519943295)
        collection.objects.link(obj)
        return obj


def _find_action(action: str, fresh: list[bpy.types.Action]) -> bpy.types.Action | None:
    for a in fresh:
        if a.name == action or a.name.startswith(action + "."):
            return a
    return None


def _import_posed(path: Path, action: str, frame: int) -> bpy.types.Object:
    before = set(bpy.data.objects)
    before_actions = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next((o for o in new if o.type == "ARMATURE"), None)
    fresh = [a for a in bpy.data.actions if a not in before_actions]
    act = _find_action(action, fresh)
    if arm is not None and act is not None:
        if arm.animation_data is None:
            arm.animation_data_create()
        assert arm.animation_data is not None
        arm.animation_data.action = act
        bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    baked: list[bpy.types.Object] = []
    for o in new:
        if o.type != "MESH" or o.name.startswith("Icosphere"):
            continue
        ev = o.evaluated_get(depsgraph)
        mesh = bpy.data.meshes.new_from_object(ev)
        mesh.transform(o.matrix_world)
        copy = bpy.data.objects.new(o.name + "_pose", mesh)
        bpy.context.scene.collection.objects.link(copy)
        baked.append(copy)
    for o in new:
        bpy.data.objects.remove(o)
    for a in fresh:
        bpy.data.actions.remove(a)
    if len(baked) > 1:
        with bpy.context.temp_override(active_object=baked[0], selected_editable_objects=baked):
            bpy.ops.object.join()
    tpl = baked[0]
    low = min(v.co.z for v in tpl.data.vertices)
    xs = [v.co.x for v in tpl.data.vertices]
    ys = [v.co.y for v in tpl.data.vertices]
    shift = mathutils.Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -low))
    tpl.data.transform(shift)
    for coll in list(tpl.users_collection):
        coll.objects.unlink(tpl)
    templates_collection().objects.link(tpl)
    tpl.name = f"tpl_{path.stem}_{frame}"
    return tpl


def place_people(
    chars: CharLibrary,
    collection: bpy.types.Collection,
    people: list[Person],
    ground_z: Callable[[float, float], float],
    scale: float,
) -> None:
    for p in people:
        z = ground_z(p.x, p.y) + p.z_off
        chars.place(
            p.kind, p.action, p.frame, collection, (p.x, p.y, z), p.face_deg - CHAR_FRONT, scale
        )
