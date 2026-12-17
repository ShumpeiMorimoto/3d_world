from your_package.bl.coded.fine._vending import vending
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("vending_white", "prop", (0.8, 0.74, 1.85), symmetric=False, grade="fine")


def build(k: Kit) -> None:
    vending(k, "pearl", "blue")
