from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._conifer import conifer
from your_package.bl.coded.spec import Spec

SPEC = Spec("pine_large", "plant", (4.8, 4.8, 9.5))


def build(k: Kit) -> None:
    conifer(k, 9.5, 2.4, 6, 1.0, 0.28)
