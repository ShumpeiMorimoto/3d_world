from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("ishidan", "structure", (3.0, 3.15, 1.4), symmetric=True)


def build(k: Kit) -> None:
    for i in range(7):
        k.box(
            0, -1.35 + i * 0.45, 0, 3.0, 0.45, 0.2 * (i + 1), "gray" if i % 2 else "lav", bevel=0.02
        )
