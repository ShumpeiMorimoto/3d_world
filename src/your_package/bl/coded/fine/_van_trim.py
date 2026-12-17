from your_package.bl.coded.fine._car_shape import Shape, cabin_half, side_x
from your_package.bl.coded.prim import Kit


def side_details(k: Kit, s: Shape) -> None:
    for sx in (-1, 1):
        for y0, y1 in ((0.62, 1.4), (1.62, 2.0)):
            yc = (y0 + y1) / 2
            k.box(
                sx * (cabin_half(s, yc) - 0.005),
                yc,
                s.belt + 0.14,
                0.04,
                y1 - y0,
                0.52,
                "glass_smoke",
                bevel=0.01,
            )
        for y in (0.42, 1.52):
            k.box(sx * (side_x(s, y) + 0.005), y, 0.4, 0.012, 0.012, s.belt - 0.4, "graphite")
            k.box(sx * (cabin_half(s, y) + 0.004), y, s.belt, 0.012, 0.012, 0.75, "graphite")
        k.box(sx * (side_x(s, 1.0) + 0.005), 0.97, 0.4, 0.012, 1.1, 0.012, "graphite")
        k.tube(
            [(sx * (side_x(s, y) + 0.018), y, 0.86) for y in (0.45, 1.2, 2.1)],
            0.02,
            "silver",
            seg=6,
        )
        k.box(sx * (side_x(s, 0.7) + 0.008), 0.7, 0.72, 0.016, 0.16, 0.03, "silver")


def hatch(k: Kit, s: Shape) -> None:
    hi = s.half_len - 0.05
    k.box(0, hi + 0.003, 1.28, 1.0, 0.03, 0.4, "glass_smoke", bevel=0.01)
    for sx in (-1, 1):
        k.box(sx * 0.5, hi + 0.004, 1.12, 0.012, 0.012, 0.6, "graphite")
    k.box(0, hi + 0.004, 1.1, 0.5, 0.012, 0.03, "silver")
    k.box(0, hi + 0.004, 1.02, 1.3, 0.012, 0.012, "graphite")
