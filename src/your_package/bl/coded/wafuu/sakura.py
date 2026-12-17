from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("sakura", "plant", (3.8, 3.0, 4.4))


def build(k: Kit) -> None:
    k.cyl(0, 0, 0, 0.3, 2.4, "dbrown", seg=8, r2=0.2)
    k.blob(0, 0, 3.2, 1.75, 1.75, 1.2, "sakura_pale")
    k.blob(1.1, 0.3, 2.7, 1.1, 1.0, 0.8, "salmon")
    k.blob(-1.0, -0.3, 2.9, 1.1, 1.0, 0.8, "sakura_pale")
