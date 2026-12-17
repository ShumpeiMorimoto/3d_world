from your_package.bl.coded.jungle._green import lump, strip
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("vine_wall", "plant", (3.35, 0.4, 3.15))
LEAF = ("olive", "palm_hi", "palm")
STEMS = (
    ((-1.2, 0.0), (-1.05, 1.3), (-1.3, 2.6)),
    ((0.1, 0.0), (0.25, 1.2), (0.0, 2.3), (0.5, 2.9)),
    ((1.2, 0.0), (1.1, 1.0), (1.35, 2.1)),
)
BRANCHES = (((-1.05, 1.3), (-0.2, 1.9)), ((0.25, 1.2), (1.0, 1.6)), ((0.0, 2.3), (-0.7, 2.7)))


def build(k: Kit) -> None:
    for stem in STEMS:
        for a, b in zip(stem, stem[1:], strict=False):
            strip(k, a, b, 0.11, -0.04, 0.07)
    for a, b in BRANCHES:
        strip(k, a, b, 0.08, -0.04, 0.06)
    nodes = [p for st in STEMS for p in st[1:]] + [b for _, b in BRANCHES]
    for i, (x, z) in enumerate(nodes):
        lump(k, 70 + i, (0.7, 0.3, 0.5), (x, -0.04, z - 0.25), LEAF, 8)
    lump(k, 99, (0.3, 0.28, 0.22), (0.7, -0.15, 1.2), ("orange", "orange", "orange"), 6)
