from your_package.bl.coded.neocity._shop import shop
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("shop_a", "building", (11.8, 11.4, 12.6))


def build(k: Kit) -> None:
    shop(k, 11.6, 9.6, 2, "pearl", "magenta", "orange")
