from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._green_line import GREEN
from your_package.bl.coded.shibuya._train import car_body, roof_gear, side_detail, underframe
from your_package.bl.coded.spec import Spec

SPEC = Spec("train_green", "vehicle", (2.95, 20.0, 4.0), symmetric=True)


def build(k: Kit) -> None:
    underframe(k, GREEN)
    car_body(k, GREEN)
    k.box(0, -10.03, GREEN.z0 + 0.1, 1.2, 0.06, 2.2, GREEN.under)
    side_detail(k, GREEN, -10.0)
    roof_gear(k, GREEN, (-6.0, 1.0), 6.5)
