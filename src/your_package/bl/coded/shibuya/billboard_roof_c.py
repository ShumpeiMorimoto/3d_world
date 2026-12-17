from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._billboard import billboard
from your_package.bl.coded.spec import Spec

SPEC = Spec("billboard_roof_c", "structure", (14.0, 2.4, 8.0))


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
