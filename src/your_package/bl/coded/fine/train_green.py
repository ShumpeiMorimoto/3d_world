from your_package.bl.coded.fine._train_body import hood, shell
from your_package.bl.coded.fine._train_lines import GREEN
from your_package.bl.coded.fine._train_roof import roof_gear
from your_package.bl.coded.fine._train_side import side_details
from your_package.bl.coded.fine._train_under import underframe
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("train_green", "vehicle", (2.95, 20.0, 4.0), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    shell(k, GREEN, cab=False)
    hood(k, GREEN, -1)
    hood(k, GREEN, 1)
    side_details(k, GREEN, cab=False)
    roof_gear(k, GREEN)
    underframe(k, GREEN)
