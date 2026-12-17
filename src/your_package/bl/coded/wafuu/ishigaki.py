from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes import stone_courses
from your_package.bl.coded.spec import Spec

SPEC = Spec("ishigaki", "structure", (4.0, 1.2, 2.4))


def build(k: Kit) -> None:
    stone_courses(k, 0, 0, 0, 4.0, 1.2, 2.4, ("gray", "lav", "kawara_hi", "slate"), rows=5, seed=3)
