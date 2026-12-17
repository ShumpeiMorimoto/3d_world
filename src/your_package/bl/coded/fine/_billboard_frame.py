from your_package.bl.coded.fine._color_panel import Frame, panel
from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._street_parts import rail, strut
from your_package.bl.coded.prim import Kit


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
    top = leg_h + board_h
    xs = (-(w / 2 - 1.0), 0.0, w / 2 - 1.0)
    for y in (0.0, 0.9):
        k.box(0, y, 0, w - 1.0, 0.25, 0.2, "graphite")
    for x in xs:
        k.box(x, 0.45, 0, 0.3, 1.9, 0.14, "graphite")
        k.tube([(x, 0.0, 0.2), (x, 0.0, leg_h + 0.05)], 0.09, "steel", seg=6)
        k.tube([(x, 0.9, 0.2), (x, 0.2, leg_h + 0.05)], 0.07, "steel", seg=6)
        strut(
            k, "yz", x - 0.04, x + 0.04, (0.0, 0.3), (0.9, 0.3 + (leg_h - 0.5) * 0.3), 0.08, "steel"
        )
    for a, b in zip(xs, xs[1:], strict=False):
        strut(k, "xz", -0.05, 0.05, (a, 0.4), (b, leg_h - 0.2), 0.1, "steel")
        strut(k, "xz", -0.05, 0.05, (b, 0.4), (a, leg_h - 0.2), 0.1, "steel")
    z = leg_h - 0.12
    k.box(0, 0.65, z, w - 0.6, 1.0, 0.08, "graphite")
    for x in (-(w / 2 - 0.5), 0.0, w / 2 - 0.5):
        k.cyl(x, 1.12, z + 0.08, 0.035, 0.9, "steel", seg=6)
    rail(k, [(-(w / 2 - 0.5), 1.12, z + 0.98), (w / 2 - 0.5, 1.12, z + 0.98)], 0.03, "steel")
    k.extrude(rrect(-w / 2, w / 2, leg_h, top, 0.2), "xz", -0.25, 0.25, frame, bevel=0.03)
    inset = 0.25
    k.box(0, -0.27, leg_h + inset, w - 2 * inset, 0.04, board_h - 2 * inset, colors[0])
    panel(
        k, Frame(), -0.29, -1, w - 2 * inset - 0.2, leg_h + inset + 0.1,
        board_h - 2 * inset - 0.2, seed, colors, accents, n=n,
    )  # fmt: skip
    for dz in (0.35, board_h - 0.35):
        k.box(0, 0.29, leg_h + dz - 0.04, w - 0.8, 0.08, 0.08, "steel")
    m = max(4, int((w - 0.8) / 1.3))
    for i in range(m):
        a = -(w - 0.8) / 2 + (w - 0.8) * i / m
        b = -(w - 0.8) / 2 + (w - 0.8) * (i + 1) / m
        lo, hi = (leg_h + 0.39, top - 0.39) if i % 2 == 0 else (top - 0.39, leg_h + 0.39)
        strut(k, "xz", 0.26, 0.33, (a, lo), (b, hi), 0.07, "steel")
    for x in xs:
        k.tube(
            [(x, 0.1, top), (x, -0.45, top + 0.38), (x, -0.8, top + 0.22)], 0.035, "steel", seg=6
        )
        k.lathe(
            [(0.0, 0.0), (0.09, 0.0), (0.16, 0.14), (0.0, 0.16)],
            "pearl",
            seg=6,
            at=(x, -0.82, top + 0.1),
        )
