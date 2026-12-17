from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._train import (
    TrainStyle,
    car_body,
    side_detail,
    underframe,
)
from your_package.bl.coded.spec import Spec

SPEC = Spec("train_yellow", "vehicle", (2.6, 16.0, 3.5), symmetric=True)
S = TrainStyle(
    w=2.6, length=16.0, body="yellow", roof="pearl", glass="glass_dk", door="steel",
    under="graphite", band="orange", gear="graphite", doors=(-4.8, 0.0, 4.8),
    z0=0.85, top=3.0, win_z=1.6, win_h=1.0, band_z=1.05, band_h=0.14, roof_h=0.3, roof_taper=0.75,
)  # fmt: skip


def build(k: Kit) -> None:
    underframe(k, S)
    car_body(k, S)
    k.box(0, -8.03, S.z0 + 0.1, 1.0, 0.06, 2.0, S.under)
    side_detail(k, S, -8.0)
    k.box(0, -3.0, 3.3, 1.2, 3.0, 0.2, S.under)
    k.box(0, 3.0, 3.3, 1.2, 3.0, 0.2, S.under)
