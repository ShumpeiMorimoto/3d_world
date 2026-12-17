from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("terminal", "prop", (0.9, 0.6, 1.8), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.8, 0.6, 0.2, "graphite", bevel=0.03)
    k.box(0, 0.1, 0.2, 0.3, 0.3, 1.1, "silver")
    k.box(0, 0, 1.3, 0.9, 0.5, 0.5, "pearl", bevel=0.05)
    k.box(0, -0.26, 1.35, 0.7, 0.04, 0.36, "glass_dk")
    k.box(0, -0.27, 1.52, 0.5, 0.03, 0.08, "cyan")
