from your_package.bl.coded.fine._bus_shape import body_ring, body_stations
from your_package.bl.coded.fine._bus_trim import trim
from your_package.bl.coded.fine._bus_wheels import wheels
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bus", "vehicle", (2.5, 10.5, 3.1), symmetric=False, grade="fine")

HVAC_STATIONS = [0.9, 1.0, 1.25, 3.7, 3.95, 4.05]
HVAC_SCALE = [0.62, 0.9, 1.0, 1.0, 0.9, 0.62]


def hvac(k: Kit) -> None:
    rings = []
    for s in HVAC_SCALE:
        w = 0.92 * s
        top = 2.95 + 0.2 * s
        right = [
            (w, 2.93),
            (w, 2.99 + 0.03 * s),
            (w - 0.12, top - 0.07),
            (w - 0.4, top - 0.02),
            (0.0, top),
        ]
        rings.append(right + [(-x, z) for x, z in reversed(right[:-1])])
    k.loft(rings, HVAC_STATIONS, "cream")
    for i in range(6):
        y = 1.3 + 0.48 * i
        k.box(0.0, y, 3.05, 1.7, 0.06, 0.05, "silver", bevel=0.01)


def build(k: Kit) -> None:
    ys = body_stations()
    k.loft(
        [body_ring(y) for y in ys],
        ys,
        "bus",
        tiers=("cream", "bus", "bus_dk"),
        split=(0.6, 0.62),
    )
    hvac(k)
    wheels(k)
    trim(k)
