from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("solar_panel", "prop", (2.0, 1.2, 1.45), symmetric=True)


def build(k: Kit) -> None:
    k.cyl(0, 0.2, 0, 0.06, 0.8, "graphite", seg=8)
    k.cyl(0, 0.2, 0, 0.3, 0.05, "graphite", seg=8)
    k.extrude([(-0.6, 0.75), (0.6, 1.3), (0.6, 1.4), (-0.6, 0.85)], "yz", -1.0, 1.0, "silver")
    k.extrude(
        [(-0.55, 0.86), (0.55, 1.36), (0.55, 1.42), (-0.55, 0.92)], "yz", -0.9, 0.9, "glass_dk"
    )
    k.extrude([(-0.55, 0.86), (0.55, 1.36), (0.55, 1.42), (-0.55, 0.92)], "yz", -0.02, 0.02, "cyan")
