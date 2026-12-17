from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._billboard import billboard
from your_package.bl.coded.spec import Spec

SPEC = Spec("billboard_roof_b", "structure", (8.0, 2.4, 7.4))


def build(k: Kit) -> None:
    billboard(
        k, 8.0, 5.2, 1.8, 17, ("red", "pearl", "yellow", "graphite"), ("pearl", "red"), "steel", n=7
    )
