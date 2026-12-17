from your_package.bl.coded.fine._billboard_frame import billboard
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("billboard_frame_c", "structure", (14.0, 2.4, 8.0), grade="fine")


def build(k: Kit) -> None:
    billboard(
        k,
        14.0,
        4.6,
        3.0,
        31,
        ("lime", "navy", "pearl", "cyan"),
        ("pearl", "navy"),
        "graphite",
        n=10,
    )
