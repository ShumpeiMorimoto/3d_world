from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("bollard", "prop", (0.22, 0.22, 0.8), symmetric=True, grade="fine")


def build(k: Kit) -> None:
    k.lathe(
        [(0, 0), (0.11, 0), (0.11, 0.03), (0.095, 0.07), (0.085, 0.09), (0, 0.09)],
        "graphite",
        seg=12,
    )
    k.lathe(
        [
            (0, 0.08),
            (0.08, 0.08),
            (0.088, 0.3),
            (0.092, 0.5),
            (0.086, 0.7),
            (0.078, 0.74),
            (0, 0.74),
        ],
        "silver",
        seg=12,
    )
    k.lathe(
        [(0, 0.5), (0.096, 0.5), (0.1, 0.52), (0.1, 0.62), (0.096, 0.64), (0, 0.64)],
        "red",
        seg=12,
    )
    k.lathe([(0, 0.545), (0.102, 0.545), (0.102, 0.555), (0, 0.555)], "pearl", seg=12)
    k.lathe([(0, 0.585), (0.102, 0.585), (0.102, 0.595), (0, 0.595)], "pearl", seg=12)
    k.lathe(
        [(0, 0.73), (0.08, 0.73), (0.085, 0.76), (0.07, 0.79), (0.04, 0.8), (0, 0.8)],
        "steel",
        seg=12,
    )
