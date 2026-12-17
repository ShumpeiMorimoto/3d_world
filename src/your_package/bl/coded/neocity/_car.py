from your_package.bl.coded.prim import Kit


def car(
    k: Kit, w: float, d: float, body_h: float, cab_h: float, body: str, trim: str, rear: str
) -> None:
    k.box(0, 0, 0.2, w * 0.8, d * 0.9, 0.3, "graphite")
    k.box(0, 0, 0.4, w, d, body_h, body, bevel=0.15, top=(w * 0.9, d * 0.92))
    k.box(
        0,
        d * 0.06,
        0.4 + body_h,
        w * 0.86,
        d * 0.52,
        cab_h,
        "glass_dk",
        bevel=0.1,
        top=(w * 0.62, d * 0.3),
    )
    k.box(0, d * 0.06, 0.4 + body_h + cab_h - 0.02, w * 0.6, d * 0.28, 0.06, body)
    k.box(0, -d / 2 - 0.01, 0.7, w * 0.76, 0.06, 0.14, trim)
    k.box(0, d / 2 + 0.01, 0.7, w * 0.8, 0.06, 0.14, rear)
    for sx in (-1, 1):
        k.box(sx * (w / 2 + 0.01), 0, 0.62, 0.05, d * 0.62, 0.1, trim)
        for sy in (-1, 1):
            k.cyl(
                sx * (w / 2 - 0.2) - 0.15,
                sy * d * 0.3,
                0.42,
                0.42,
                0.3,
                "graphite",
                seg=10,
                axis="x",
            )
            k.cyl(
                sx * (w / 2 - 0.2) - 0.15 + 0.12 * sx,
                sy * d * 0.3,
                0.42,
                0.2,
                0.3,
                "silver",
                seg=8,
                axis="x",
            )
