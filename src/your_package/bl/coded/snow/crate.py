from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("crate", "prop", (1.3, 1.1, 1.5))


def build(k: Kit) -> None:
    for x, y, s, rz in ((0.0, 0.0, 0.9, 0.0), (-0.2, 0.05, 0.6, 0.5)):
        z = 0.0 if s == 0.9 else 0.9
        k.box(x, y, z, s, s, s, "plank", rz=rz)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box(x + sx * s * 0.46, y + sy * s * 0.46, z, 0.08, 0.08, s + 0.04, "log", rz=rz)
        k.box(x, y, z + s * 0.45, s + 0.04, s + 0.04, 0.08, "log", rz=rz)
        k.box(x, y, z + s * 0.1, s + 0.04, s + 0.04, 0.08, "log", rz=rz)
    k.box(-0.2, 0.05, 1.5, 0.66, 0.66, 0.1, "snow", rz=0.5)
    k.box(0.5, -0.3, 0, 0.5, 0.4, 0.14, "snow")
