from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._billboard import billboard
from your_package.bl.coded.spec import Spec

SPEC = Spec("billboard_roof_a", "structure", (12.0, 2.4, 7.4))


def build(k: Kit) -> None:
    billboard(
        k, 12.0, 4.6, 2.4, 3, ("navy", "magenta", "cyan", "pearl"), ("cyan", "magenta"), "graphite"
    )
