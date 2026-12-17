from your_package.bl.coded.jungle._green import lump, strip
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("vine_hang", "plant", (1.9, 0.8, 6.0))
LEAF = ("palm_hi", "palm", "palm")
STRANDS = (
    (-0.6, 4.2),
    (-0.38, 5.5),
    (-0.14, 3.0),
    (0.1, 5.0),
    (0.34, 3.6),
    (0.58, 4.6),
    (0.0, 2.2),
)


def build(k: Kit) -> None:
    lump(k, 61, (1.4, 0.8, 0.6), (0, 0, 5.4), ("palm", "jungle_dk", "jungle_dk"), 10)
    for i, (x, ln) in enumerate(STRANDS):
        y = 0.12 * ((i % 3) - 1)
        sway = 0.12 * (1 if i % 2 else -1)
        mid = 5.5 - ln * 0.5
        strip(k, (x, 5.5), (x + sway, mid), 0.26, y, 0.05, w1=0.16)
        strip(k, (x + sway, mid), (x, 5.5 - ln), 0.16, y, 0.05, w1=0.06)
        for j, f in enumerate((0.85, 0.6, 0.35, 0.12)):
            if (i + j) % 4 == 3:
                continue
            s = 1 if (i + j) % 2 else -1
            lump(k, 62 + 4 * i + j, (0.55, 0.3, 0.5), (x + s * 0.2, y, 5.5 - ln * (1 - f)), LEAF, 7)
