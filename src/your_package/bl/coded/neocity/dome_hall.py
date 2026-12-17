from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import openings
from your_package.bl.coded.spec import Spec

SPEC = Spec("dome_hall", "building", (20.4, 23.1, 18.8), symmetric=True)
LAYERS = ((10.0, 9.0), (9.0, 7.0), (7.0, 4.2), (4.2, 1.0))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 10.0, 4.0, "silver", seg=16)
    k.cyl(0, 0, 1.2, 10.15, 1.8, "glass", seg=16)
    k.cyl(0, 0, 3.8, 10.3, 0.4, "cyan", seg=16)
    z = 4.2
    for r1, r2 in LAYERS:
        k.cyl(0, 0, z, r1, 2.7, "pearl", seg=16, r2=r2)
        k.cyl(0, 0, z + 2.7, r2 + 0.15, 0.2, "steel", seg=16)
        z += 2.9
    k.cyl(0, 0, z - 0.2, 0.3, 3.2, "steel", seg=8)
    k.box(0, -10.2, 0.0, 8.0, 3.0, 4.6, "silver", bevel=0.05)
    k.box(0, -11.5, 4.6, 9.0, 3.0, 0.3, "magenta")
    openings(k, "front", -11.65, [0.0], 0.0, 2.8, 2.8, "graphite", "glass_dk")
    k.box(0, -10.0, 4.0, 8.0, 0.2, 0.4, "cyan")
