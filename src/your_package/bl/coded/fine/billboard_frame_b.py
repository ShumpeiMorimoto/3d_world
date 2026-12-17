from your_package.bl.coded.fine._billboard_frame import billboard
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("billboard_frame_b", "structure", (8.0, 2.4, 7.4), grade="fine")


def build(k: Kit) -> None:
    billboard(
        k, 8.0, 5.2, 1.8, 17, ("red", "pearl", "yellow", "graphite"), ("pearl", "red"), "steel", n=7
    )
