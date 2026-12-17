from your_package.bl.coded.fine._tree_crown import Lump, TreeDef, build_tree
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_tree_wide", "tree", (9.2, 7.6, 8.4), symmetric=False, grade="fine")

DEF = TreeDef(
    seed=37,
    trunk=[(0.0, 0.0, 0.3), (0.1, 0.04, 1.5), (-0.1, 0.0, 2.7), (-0.05, 0.1, 3.6)],
    trunk_r=[0.3, 0.24, 0.19, 0.15],
    lumps=[
        Lump((-2.9, -0.8, 5.8), 1.45, flat=0.7),
        Lump((-1.5, 1.9, 6.6), 1.4, flat=0.7),
        Lump((1.6, 1.9, 6.4), 1.4, flat=0.7),
        Lump((2.9, -0.3, 5.9), 1.45, flat=0.7),
        Lump((0.9, -2.0, 6.3), 1.4, flat=0.7),
        Lump((-0.3, 0.1, 7.6), 1.5, flat=0.75),
    ],
    flare=0.55,
    sink=0.25,
)


def build(k: Kit) -> None:
    build_tree(k, DEF)
