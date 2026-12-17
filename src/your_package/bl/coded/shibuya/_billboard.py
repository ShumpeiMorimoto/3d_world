from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shibuya._compose import Frame, paint, strut


def billboard(
    k: Kit,
    w: float,
    board_h: float,
    leg_h: float,
    seed: int,
    colors: tuple[str, ...],
    accents: tuple[str, str],
    frame: str,
    n: int = 8,
) -> None:
    depth = 0.5
    k.box(0, 0.5, 0, w - 1.0, 1.9, 0.2, "graphite")
    xs = (-(w / 2 - 1.0), 0.0, w / 2 - 1.0)
    for x in xs:
        k.box(x, 0, 0.2, 0.3, 0.3, leg_h - 0.2, "steel")
        k.box(x, 0.9, 0.2, 0.2, 0.2, leg_h - 0.2, "steel")
        strut(k, "yz", x - 0.08, x + 0.08, (0.0, 0.2), (0.9, leg_h), 0.12, "steel")
    for a, b in zip(xs, xs[1:], strict=False):
        strut(k, "xz", -0.06, 0.06, (a, 0.3), (b, leg_h - 0.1), 0.12, "steel")
        strut(k, "xz", -0.06, 0.06, (b, 0.3), (a, leg_h - 0.1), 0.12, "steel")
    k.box(0, 0.45, leg_h - 0.2, w - 0.4, 1.0, 0.25, "graphite")
    k.box(0, 0, leg_h, w, depth, board_h, frame)
    inset = 0.25
    k.box(0, -depth / 2 - 0.02, leg_h + inset, w - 2 * inset, 0.04, board_h - 2 * inset, colors[0])
    paint(
        k, Frame(), -depth / 2 - 0.04, -1, w - 2 * inset - 0.2, leg_h + inset + 0.1,
        board_h - 2 * inset - 0.2, seed, colors, accents, n=n,
    )  # fmt: skip
    for x in range(-int(w / 2) + 1, int(w / 2), 2):
        k.box(x, depth / 2 + 0.08, leg_h + 0.3, 0.14, 0.16, board_h - 0.6, "graphite")
    for x in xs:
        k.box(x, -depth / 2 - 0.3, leg_h + board_h, 0.1, 0.6, 0.1, "steel")
        k.box(x, -depth / 2 - 0.55, leg_h + board_h - 0.05, 0.3, 0.2, 0.15, "pearl")
