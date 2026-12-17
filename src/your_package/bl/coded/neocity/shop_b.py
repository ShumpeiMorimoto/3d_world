from your_package.bl.coded.neocity._shop import shop
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("shop_b", "building", (9.6, 9.6, 8.6))


def build(k: Kit) -> None:
    shop(k, 9.4, 8.0, 1, "silver", "cyan", "orange")
