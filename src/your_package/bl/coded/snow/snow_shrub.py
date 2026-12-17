from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("snow_shrub", "plant", (2.1, 1.5, 1.0))


def build(k: Kit) -> None:
    k.blob(-0.2, 0, 0.5, 0.9, 0.75, 0.5, "pine", sub=2)
    k.blob(0.6, 0.2, 0.35, 0.5, 0.5, 0.35, "palm", sub=2)
    k.blob(-0.2, 0, 0.78, 0.72, 0.6, 0.24, "snow", sub=2)
    k.blob(0.6, 0.2, 0.62, 0.4, 0.4, 0.14, "snow", sub=2)
