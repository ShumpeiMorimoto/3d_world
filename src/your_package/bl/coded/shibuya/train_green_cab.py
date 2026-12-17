from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._green_line import GREEN as S
from your_package.bl.coded.shibuya._train import car_body, roof_gear, side_detail, underframe
from your_package.bl.coded.spec import Spec

SPEC = Spec("train_green_cab", "vehicle", (2.95, 20.0, 4.0), symmetric=True)
NOSE = 8.7


def build(k: Kit) -> None:
    underframe(k, S)
    car_body(k, S, -NOSE)
    z = S.top + S.roof_h
    k.extrude(
        [(-10.0, S.z0), (-10.0, 2.55), (-NOSE, z), (-NOSE, S.z0)], "yz", -S.w / 2, S.w / 2, S.body
    )
    k.box(0, -10.02, S.z0 + 0.1, 2.7, 0.06, 1.5, "graphite")
    k.box(0, -10.0, 1.0, S.w, 0.04, 0.2, S.band)
    for sx in (-1, 1):
        k.box(sx * 0.95, -10.06, 1.35, 0.4, 0.06, 0.22, "pearl")
    k.box(0, -10.06, 1.35, 0.02, 0.06, 1.0, S.door)
    a, b = (-10.0, 2.55), (-NOSE, z)
    nx, nz = -0.68, 0.74
    for t0, t1, depth, half, color in (
        (0.0, 1.0, 0.03, 1.38, "graphite"),
        (0.08, 0.92, 0.05, 1.2, S.glass),
    ):
        p = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
        q = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
        k.extrude(
            [p, q, (q[0] + nx * depth, q[1] + nz * depth), (p[0] + nx * depth, p[1] + nz * depth)],
            "yz",
            -half,
            half,
            color,
        )
    side_detail(k, S, -NOSE)
    roof_gear(k, S, (-4.0, 2.0), 7.0)
