from your_package.bl.coded.neocity._stepped import stepped_tower
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("tower_stepped_navy", "tower", (14.5, 12.5, 70.0))


def build(k: Kit) -> None:
    stepped_tower(k, "navy", "glass_dk", "steel", "glass", "magenta", "mint", "magenta")
