from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bare_tree", "plant", (4.2, 4.0, 5.5))


def build(k: Kit) -> None:
    for z, r in ((0.0, 0.3), (1.6, 0.22), (3.0, 0.15)):
        k.cyl(0, 0, z, r, 1.7, "log", seg=6, r2=r * 0.7)
    for z, rz, ln in (
        (1.5, 0.3, 2.3), (2.0, 2.6, 2.2), (2.6, 4.4, 2.2), (3.2, 1.5, 1.9),
        (3.7, 3.5, 1.5), (4.2, 5.6, 1.2), (4.7, 0.9, 0.9),
    ):  # fmt: skip
        k.extrude(
            [(0.0, z), (ln, z + 0.35), (ln, z + 0.45), (0.0, z + 0.3)],
            "xz",
            -0.07,
            0.07,
            "dbrown",
            rz=rz,
        )
        k.extrude(
            [(0.3, z + 0.2), (ln, z + 0.45), (ln, z + 0.5), (0.3, z + 0.3)],
            "xz",
            -0.09,
            0.09,
            "snow",
            rz=rz,
        )
        s = ln * 0.55
        k.extrude(
            [(s, z + 0.28), (s + 0.55, z + 0.78), (s + 0.6, z + 0.72), (s + 0.1, z + 0.22)],
            "xz",
            -0.045,
            0.045,
            "dbrown",
            rz=rz + 0.6,
        )
    k.box(0, 0, 4.4, 0.24, 0.24, 1.0, "dbrown", top=(0.05, 0.05))
    k.box(0, 0, 0, 1.3, 1.3, 0.2, "snow", top=(0.9, 0.9))
