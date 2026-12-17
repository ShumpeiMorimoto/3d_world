from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ishidatami", "prop", (2.0, 2.0, 0.1), symmetric=True)


def build(k: Kit) -> None:
    for i in range(3):
        for j in range(3):
            k.box(
                (i - 1) * 0.68,
                (j - 1) * 0.68,
                0,
                0.64,
                0.64,
                0.1,
                "gray" if (i + j) % 2 else "lav",
                bevel=0.02,
            )
