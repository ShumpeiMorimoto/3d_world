from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("charging_stand", "prop", (0.9, 1.0, 1.75), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0.1, 0, 0.9, 1.0, 0.08, "graphite", bevel=0.03)
    k.box(0, 0.2, 0.08, 0.5, 0.35, 1.5, "pearl", bevel=0.05)
    k.box(0, 0.2, 1.6, 0.56, 0.4, 0.15, "cyan", bevel=0.03)
    k.box(0, 0.01, 0.9, 0.32, 0.03, 0.4, "glass_dk")
    k.box(0, 0.01, 1.35, 0.3, 0.03, 0.06, "lime")
    k.box(0, -0.2, 0.08, 0.5, 0.3, 0.02, "lime")
