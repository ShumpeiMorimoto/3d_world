from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("hedge_trim", "plant", (3.0, 1.0, 1.4), symmetric=True)


def build(k: Kit) -> None:
    k.box(0, 0, 0, 3.0, 1.0, 0.5, "pearl", bevel=0.04)
    k.box(0, -0.51, 0.2, 2.4, 0.03, 0.08, "cyan")
    k.box(0, 0, 0.5, 2.8, 0.8, 0.9, "leaf", bevel=0.15)
    k.box(0, 0, 1.2, 2.2, 0.5, 0.2, "green", bevel=0.05)
