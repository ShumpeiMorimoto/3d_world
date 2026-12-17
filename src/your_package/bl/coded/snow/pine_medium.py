from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._conifer import conifer
from your_package.bl.coded.spec import Spec

SPEC = Spec("pine_medium", "plant", (3.6, 3.6, 6.2))


def build(k: Kit) -> None:
    conifer(k, 6.2, 1.8, 5, 0.7, 0.2)
