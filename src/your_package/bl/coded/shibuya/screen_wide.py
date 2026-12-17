from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("screen_wide", "structure", (16.0, 0.6, 9.0))


def build(k: Kit) -> None:
    k.box(0, 0.05, 0, 16.0, 0.4, 9.0, "steel")
    k.box(0, -0.17, 0.3, 15.4, 0.06, 8.4, "navy")
    paint(
        k, Frame(), -0.2, -1, 15.2, 0.4, 8.2, 11, ("navy", "cyan", "yellow", "pearl", "red"),
        ("yellow", "red"), n=10,
    )  # fmt: skip
    k.box(0, -0.2, 8.7, 16.0, 0.1, 0.3, "steel")
