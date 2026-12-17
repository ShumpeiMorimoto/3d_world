from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._conifer import conifer
from your_package.bl.coded.spec import Spec

SPEC = Spec("pine_small", "plant", (2.2, 2.2, 3.4))


def build(k: Kit) -> None:
    conifer(k, 3.4, 1.1, 4, 0.4, 0.12)
