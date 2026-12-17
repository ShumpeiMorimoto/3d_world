from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint
from your_package.bl.coded.spec import Spec

SPEC = Spec("screen_tall", "structure", (7.0, 0.6, 14.0))


def build(k: Kit) -> None:
    k.box(0, 0.05, 0, 7.0, 0.4, 14.0, "steel")
    k.box(0, -0.17, 0.3, 6.4, 0.06, 13.4, "graphite")
    paint(
        k, Frame(), -0.2, -1, 6.2, 0.4, 13.2, 23, ("graphite", "lime", "magenta", "pearl", "cyan"),
        ("lime", "magenta"), n=9,
    )  # fmt: skip
    k.box(0, -0.2, 13.7, 7.0, 0.1, 0.3, "graphite")
