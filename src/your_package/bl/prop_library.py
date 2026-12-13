import json
import sys

import bpy

from your_package.bl.kit_library import KitLibrary
from your_package.bl.prop_item import Item

STRETCH_TO_LENGTH = {"car_sedan": 4.2}
MAX_STRETCH = 1.2


class PropLibrary:
    def __init__(self) -> None:
        self.kit = KitLibrary(
            "ai3d",
            "street",
            root_glob="../street",
            file_glob="*.glb",
            center_xy=True,
            ground=True,
            unique_materials=True,
        )
        meta = json.loads((self.kit.gltf_root / "props.json").read_text(encoding="utf-8"))
        self.heights = {name: float(v["height_m"]) for name, v in meta.items()}
        self._warned: set[str] = set()

    def has(self, name: str) -> bool:
        ok = name in self.kit.names() and name in self.heights
        if not ok and name not in self._warned:
            self._warned.add(name)
            print(f"[props] WARNING missing ai3d prop '{name}', skipped", file=sys.stderr)
        return ok

    def height(self, name: str, scale: float = 1.0) -> float:
        return self.heights[name] * scale

    def place(
        self, name: str, coll: bpy.types.Collection, item: Item, extra_scale: float = 1.0
    ) -> bpy.types.Object | None:
        if not self.has(name):
            return None
        fit = self.heights[name] / self.kit.size(name)[2]
        obj = self.kit.place(
            name,
            coll,
            (item.x, item.y, item.z),
            item.yaw,
            scale=fit * item.scale * extra_scale,
        )
        if name in STRETCH_TO_LENGTH:
            natural = self.kit.size(name)[1] * fit
            obj.scale.y *= min(MAX_STRETCH, STRETCH_TO_LENGTH[name] / natural)
        return obj

    def report(self, name: str) -> str:
        w, d, h = self.kit.size(name)
        fit = self.heights[name] / h
        return f"{name} size=({w * fit:.2f},{d * fit:.2f},{h * fit:.2f})"
