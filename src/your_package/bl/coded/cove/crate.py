from your_package.bl.coded.cove._parts import laps, posts
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("crate", "prop", (1.16, 1.16, 0.9))


def build(k: Kit) -> None:
    k.box(0, 0, 0, 0.9, 0.9, 0.86, "plank")
    laps(k, 0.9, 0.9, 0, 0.86, "driftwood", 2)
    posts(k, 0.9, 0.9, 0, 0.86, "dbrown")
    k.box(0, 0, 0.86, 0.96, 0.96, 0.04, "dbrown")
    k.box(0, 0, 0.88, 0.5, 0.16, 0.02, "driftwood", rz=0.6)
