from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._blade import blade
from your_package.bl.coded.spec import Spec

SPEC = Spec("sign_blade_b", "prop", (0.42, 1.4, 12.0))


def build(k: Kit) -> None:
    blade(k, 1.4, 12.0, 9, ("red", "pearl", "graphite", "cyan"), ("pearl", "cyan"), 8)
