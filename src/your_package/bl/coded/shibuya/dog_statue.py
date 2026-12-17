from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("dog_statue", "structure", (1.7, 2.1, 3.25))
Z = 1.0


def build(k: Kit) -> None:
    k.box(0, 0, 0, 1.7, 1.7, 0.25, "stone")
    k.box(0, 0, 0.25, 1.4, 1.4, 0.6, "stone")
    k.box(0, 0, 0.85, 1.55, 1.55, 0.15, "graphite")
    prof = [
        (0.85, 0.0), (0.95, 0.45), (0.75, 1.0), (0.3, 1.45), (0.1, 1.72), (0.0, 1.95),
        (-0.4, 2.0), (-0.66, 1.84), (-0.7, 1.7), (-0.5, 1.62), (-0.36, 1.55), (-0.42, 1.2),
        (-0.48, 0.5), (-0.5, 0.0),
    ]  # fmt: skip
    k.extrude([(y, z + Z) for y, z in prof], "yz", -0.26, 0.26, "bronze")
    k.box(0, -0.28, Z + 1.55, 0.54, 0.62, 0.55, "bronze")
    k.box(0, -0.62, Z + 1.62, 0.34, 0.3, 0.2, "bronze")
    k.box(0, -0.78, Z + 1.7, 0.16, 0.06, 0.1, "graphite")
    for sx in (-1, 1):
        k.box(sx * 0.14, -0.58, Z, 0.2, 0.2, 1.3, "bronze")
        k.box(sx * 0.14, -0.66, Z, 0.24, 0.3, 0.1, "bark")
        k.box(sx * 0.4, 0.45, Z, 0.3, 0.8, 0.75, "bronze")
        k.box(sx * 0.4, 0.15, Z, 0.3, 0.3, 0.1, "bark")
        k.box(sx * 0.2, -0.38, Z + 1.9, 0.12, 0.2, 0.34, "bark", top=(0.06, 0.1))
        k.box(sx * 0.12, -0.44, Z + 1.78, 0.08, 0.08, 0.08, "graphite")
    k.box(0, 0.98, Z, 0.2, 0.5, 0.18, "bark")
