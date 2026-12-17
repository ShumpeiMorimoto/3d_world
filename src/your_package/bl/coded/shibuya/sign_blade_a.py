from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._blade import blade
from your_package.bl.coded.spec import Spec

SPEC = Spec("sign_blade_a", "prop", (0.42, 1.0, 8.0))


def build(k: Kit) -> None:
    blade(k, 1.0, 8.0, 4, ("magenta", "pearl", "navy", "yellow"), ("yellow", "pearl"), 7)
