from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("info_board", "prop", (1.5, 0.3, 2.15), symmetric=False, grade="fine")

FACE = -0.05
TILES = (
    (-0.52, 1.28, 0.5, 0.34, "yellow"),
    (0.02, 1.28, 0.5, 0.34, "pearl"),
    (-0.52, 0.95, 0.3, 0.28, "pearl"),
    (-0.18, 0.95, 0.3, 0.28, "leaf"),
    (0.16, 0.95, 0.36, 0.28, "yellow"),
)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        x = sx * 0.6
        k.lathe(
            [(0, 0), (0.1, 0), (0.1, 0.03), (0.07, 0.08), (0.05, 0.2), (0.045, 1.95), (0, 1.95)],
            "graphite",
            seg=8,
            at=(x, 0.08, 0.0),
        )
    k.extrude(rrect(-0.72, 0.72, 0.8, 1.93, 0.05), "xz", -0.02, 0.18, "steel", bevel=0.015)
    k.box(0, FACE - 0.012, 0.9, 1.2, 0.02, 0.92, "pearl")
    k.box(0, FACE - 0.025, 1.7, 1.2, 0.02, 0.18, "blue")
    for x, z, w, h, c in TILES:
        k.box(x + w / 2, FACE - 0.025, z, w, 0.02, h, c)
    k.tube(
        [(-0.55, FACE - 0.04, 0.99), (-0.2, FACE - 0.04, 1.2), (0.3, FACE - 0.04, 1.0)],
        0.014,
        "red",
        seg=6,
    )
    roof = [(-0.15, 1.95), (0.15, 1.95), (0.15, 2.07), (0.1, 2.15), (-0.1, 2.15), (-0.15, 2.07)]
    k.extrude(roof, "yz", -0.75, 0.75, "silver", bevel=0.015)
