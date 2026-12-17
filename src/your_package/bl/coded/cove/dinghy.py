from your_package.bl.coded.cove._ship import bulwark, layer
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("dinghy", "ship", (2.0, 4.6, 1.0))
ST = [(-2.3, 0.1), (-1.5, 0.75), (0.0, 0.95), (1.5, 0.8), (2.3, 0.55)]


def build(k: Kit) -> None:
    layer(k, ST, 0.55, 0.0, 0.3, "dbrown")
    layer(k, ST, 1.0, 0.3, 0.7, "plank")
    bulwark(k, ST, 0.7, 0.9, "driftwood", 1.0, 0.86)
    for y in (-0.8, 0.5):
        k.box(0, y, 0.7, 1.5, 0.3, 0.1, "driftwood")
    k.box(0, 2.2, 0.7, 1.0, 0.1, 0.3, "driftwood")
    for s in (-1, 1):
        k.box(s * 0.9, 0.0, 0.85, 0.1, 2.6, 0.06, "rope", rz=0.12 * s)
    k.box(0, -2.3, 0.6, 0.3, 0.3, 0.4, "rope")
