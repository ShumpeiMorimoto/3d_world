from your_package.bl.coded.prim import Kit

SEGS = ((0.0, 0.9, 0.14, 0.38, 0.2), (0.9, 1.8, 0.38, 0.34, 0.0), (1.8, 2.7, 0.34, 0.04, -0.3))


def frond(
    k: Kit, x: float, y: float, zc: float, ang: float, length: float, color: str, lift: float = 0.0
) -> None:
    f = length / 2.7
    for a, b, wa, wb, dz in SEGS:
        poly = [(a * f, -wa * f), (b * f, -wb * f), (b * f, wb * f), (a * f, wa * f)]
        k.extrude(poly, "xy", zc + dz + lift, zc + dz + lift + 0.2, color, rz=ang, at=(x, y))
