import random

from your_package.bl.coded.jungle._moss_mass import drape_mass, mound
from your_package.bl.coded.jungle._pyramid import LIT, MIDT, course, slab
from your_package.bl.coded.jungle._stone import DARK, mask
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("pyramid_shrine", "building", (8.1, 8.2, 6.8))
BODY, FLOOR = 6.2, 0.45


def pillar(k: Kit, x: float, y: float) -> None:
    k.cyl(x, y, FLOOR, 0.55, 0.25, DARK, seg=8)
    for i in range(3):
        k.cyl(x, y, FLOOR + 0.25 + i * 0.75, 0.4, 0.75, LIT if i % 2 == 0 else MIDT, seg=8)
    k.box(x, y, FLOOR + 2.5, 1.0, 1.0, 0.3, DARK)


def build(k: Kit) -> None:
    rnd = random.Random(5)
    half = BODY / 2
    k.box(0, 0, 0, 8.0, 8.0, FLOOR, MIDT)
    k.box(0, 0, FLOOR, BODY, BODY, 2.8, DARK)
    door = 1.0
    spans = {
        "f": [(-half + 0.5, -door - 0.3), (door + 0.3, half - 0.5)],
        "b": [(-half + 0.5, half - 0.5)],
        "l": [(-half + 0.5, half - 0.5)],
        "s": [(-half + 0.5, half - 0.5)],
    }
    for f, sp in spans.items():
        for z, h in ((0.0, 0.95), (0.95, 0.95), (1.9, 0.9)):
            if f == "f" and z == 1.9:
                continue
            course(k, f, half, FLOOR + z, h, rnd, sp, 1.4, 2.2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for z, h, c in ((0.0, 1.4, LIT), (1.4, 1.4, MIDT)):
                    k.box(sx * (half + 0.1 - 0.4), sy * (half + 0.1 - 0.4), FLOOR + z + 0.04,
                          0.8, 0.8, h - 0.08, c)  # fmt: skip
    slab(k, "f", half, 0.0, FLOOR + 1.9, 2.9, 0.9, 0.22, LIT)
    for s in (-1, 1):
        slab(k, "f", half, s * (door + 0.15), FLOOR, 0.3, 1.9, 0.25, MIDT)
        pillar(k, s * 2.1, -3.65)
    for f in "bls":
        mask(k, f, half if f != "l" else -half, 0.0, FLOOR + 1.0, 1.0)
    z = FLOOR + 2.8
    k.box(0, 0, z, 7.0, 7.0, 0.4, LIT)
    k.box(0, 0, z + 0.4, 6.0, 6.0, 0.3, MIDT)
    k.box(0, -0.2, z + 0.7, 5.4, 0.7, 1.7, MIDT)
    for i in range(6):
        k.box(-2.5 + i, -0.2, z + 2.4, 0.6, 0.7, 1.1, "ochre" if i % 2 else LIT)
    slab(k, "f", 0.15, 0.0, z + 1.2, 1.6, 0.8, 0.3, "clay")
    mound(k, (1.2, 1.4, z + 0.7), 3.0, 2.4, 0.8, 41)
    mound(k, (-2.4, -3.0, FLOOR), 2.6, 2.2, 0.8, 43)
    for i, (f, u) in enumerate((("f", -2.4), ("s", 1.5), ("l", -1.0), ("b", 1.8))):
        drape_mass(k, f, 3.5, u, z, 2.2, 1.4, 60 + i)
