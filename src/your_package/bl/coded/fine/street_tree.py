from your_package.bl.coded.fine._tree_crown import Lump, TreeDef, build_tree
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("street_tree", "tree", (5.6, 4.9, 6.6), symmetric=False, grade="fine")

DEF = TreeDef(
    seed=11,
    trunk=[(0.0, 0.0, 0.3), (0.06, -0.02, 1.2), (-0.1, 0.04, 2.1), (-0.12, 0.08, 2.9)],
    trunk_r=[0.22, 0.17, 0.14, 0.11],
    lumps=[
        Lump((-1.3, -0.7, 4.7), 1.35),
        Lump((1.3, -0.4, 4.9), 1.3),
        Lump((0.2, 1.3, 5.1), 1.3),
        Lump((-0.2, 0.1, 5.9), 1.35),
    ],
)


def build(k: Kit) -> None:
    build_tree(k, DEF)
