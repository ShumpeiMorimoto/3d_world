from your_package.bl.coded.prim import Kit
from your_package.bl.coded.spec import Spec

SPEC = Spec("guard_rail", "prop", (2.0, 0.12, 0.95), symmetric=True, grade="fine")

POST_X = 0.95
RAILS = (0.8, 0.47)


def build(k: Kit) -> None:
    for sx in (-1, 1):
        x = sx * POST_X
        k.lathe(
            [
                (0, 0),
                (0.06, 0),
                (0.06, 0.03),
                (0.04, 0.07),
                (0.036, 0.2),
                (0.036, 0.82),
                (0.05, 0.86),
                (0.058, 0.9),
                (0.04, 0.94),
                (0, 0.95),
            ],
            "pearl",
            seg=8,
            at=(x, 0.0, 0.0),
        )
        for z in RAILS:
            k.lathe(
                [(0, z - 0.04), (0.052, z - 0.04), (0.052, z + 0.04), (0, z + 0.04)],
                "steel",
                seg=8,
                at=(x, 0.0, 0.0),
            )
        k.box(x, -0.05, 0.22, 0.05, 0.024, 0.11, "red", bevel=0.008)
    for z in RAILS:
        k.tube([(-POST_X, 0.0, z), (0.0, 0.0, z - 0.01), (POST_X, 0.0, z)], 0.03, "pearl", seg=8)
