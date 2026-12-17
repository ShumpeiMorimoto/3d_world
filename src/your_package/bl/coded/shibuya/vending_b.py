from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._vending import vending
from your_package.bl.coded.spec import Spec

SPEC = Spec("vending_b", "prop", (0.8, 0.74, 1.85))


def build(k: Kit) -> None:
    vending(k, "blue", "orange")
