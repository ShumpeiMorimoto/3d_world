from your_package.bl.coded.prim import Kit


def a_frame(
    k: Kit,
    plane: str,
    at: float,
    hb: float,
    ht: float,
    z0: float,
    z1: float,
    t: float,
    leg: str,
    brace: str,
) -> None:
    """Trapezoid frame (two legs, X braces, mid beam) (xz plane: at = y; yz plane: at = x)."""
    a0, a1 = at - t / 2, at + t / 2
    zm = (z0 + z1) / 2
    w = 0.3
    for s in (-1, 1):
        k.extrude(
            [(s * hb, z0), (s * (hb - w), z0), (s * (ht - w), z1), (s * ht, z1)], plane, a0, a1, leg
        )
    hm = (hb + ht) / 2
    for s in (-1, 1):
        k.extrude(
            [
                (s * (hb - w), z0 + 0.4),
                (s * (hb - 2 * w), z0 + 0.4),
                (-s * (ht - 2 * w), z1 - 0.4),
                (-s * (ht - w), z1 - 0.4),
            ],
            plane,
            a0 + 0.04,
            a1 - 0.04,
            brace,
        )
    k.extrude(
        [(-hm, zm - 0.12), (hm, zm - 0.12), (hm, zm + 0.12), (-hm, zm + 0.12)],
        plane,
        a0 - 0.02,
        a1 + 0.02,
        leg,
    )
