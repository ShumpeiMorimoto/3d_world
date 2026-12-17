from your_package.bl.coded.fine._train_body import hood, shell
from your_package.bl.coded.fine._train_cab import front
from your_package.bl.coded.fine._train_lines import GREEN_CAB
from your_package.bl.coded.fine._train_roof import roof_gear
from your_package.bl.coded.fine._train_side import side_details
from your_package.bl.coded.fine._train_under import underframe
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("train_green_cab", "vehicle", (2.95, 20.0, 4.0), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    shell(k, GREEN_CAB, cab=True)
    hood(k, GREEN_CAB, 1)
    front(k, GREEN_CAB)
    side_details(k, GREEN_CAB, cab=True)
    roof_gear(k, GREEN_CAB)
    underframe(k, GREEN_CAB)
