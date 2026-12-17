from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._blade import blade
from your_package.bl.coded.spec import Spec

SPEC = Spec("sign_blade_c", "prop", (0.42, 1.2, 6.0))


def build(k: Kit) -> None:
    blade(k, 1.2, 6.0, 21, ("lime", "navy", "pearl", "orange"), ("pearl", "navy"), 6)
