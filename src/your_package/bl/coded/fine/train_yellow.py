from your_package.bl.coded.fine._train_body import hood, shell
from your_package.bl.coded.fine._train_lines import YELLOW
from your_package.bl.coded.fine._train_roof import roof_gear
from your_package.bl.coded.fine._train_side import side_details
from your_package.bl.coded.fine._train_under import underframe
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("train_yellow", "vehicle", (2.6, 16.0, 3.5), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    shell(k, YELLOW, cab=False)
    hood(k, YELLOW, -1)
    hood(k, YELLOW, 1)
    side_details(k, YELLOW, cab=False)
    roof_gear(k, YELLOW)
    underframe(k, YELLOW)
