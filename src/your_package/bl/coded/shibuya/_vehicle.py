from your_package.bl.coded.prim import Kit


def wheels(
    k: Kit,
    track: float,
    ys: tuple[float, ...],
    r: float,
    w: float,
    tyre: str = "graphite",
    hub: str = "silver",
    seg: int = 10,
) -> None:
    for sx in (-1, 1):
        for y in ys:
            k.cyl(sx * track / 2 - w / 2, y, r, r, w, tyre, seg=seg, axis="x")
            if hub:
                k.cyl(
                    sx * (track / 2 + w / 2) - (0.04 if sx < 0 else 0.0),
                    y,
                    r,
                    r * 0.55,
                    0.04,
                    hub,
                    seg=8,
                    axis="x",
                )
