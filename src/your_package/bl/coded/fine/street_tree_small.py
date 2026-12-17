from your_package.bl.coded.fine._tree_crown import Lump, TreeDef, build_tree
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_tree_small", "tree", (3.5, 2.7, 4.3), symmetric=False, grade="fine")

DEF = TreeDef(
    seed=23,
    trunk=[(0.0, 0.0, 0.25), (0.04, 0.02, 0.9), (-0.05, 0.03, 1.5), (-0.06, 0.04, 2.0)],
    trunk_r=[0.16, 0.12, 0.1, 0.08],
    lumps=[
        Lump((-0.55, -0.35, 3.0), 1.0, flat=0.95),
        Lump((0.6, 0.25, 3.1), 0.95, flat=0.95),
        Lump((0.0, 0.05, 3.75), 0.9, flat=0.95),
    ],
    flare=0.3,
)


def build(k: Kit) -> None:
    build_tree(k, DEF)
