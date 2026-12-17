from your_package.bl.coded.prim import Kit

Stations = list[tuple[float, float]]


def hw_at(st: Stations, y: float) -> float:
    for (y0, h0), (y1, h1) in zip(st, st[1:], strict=False):
        if y0 <= y <= y1:
            return h0 + (h1 - h0) * (y - y0) / (y1 - y0)
    return st[-1][1]


def layer(k: Kit, st: Stations, f: float, z0: float, z1: float, color: str) -> None:
    right = [(f * h, y) for y, h in st]
    left = [(-f * h, y) for y, h in reversed(st)]
    k.extrude(right + left, "xy", z0, z1, color)


def bulwark(
    k: Kit, st: Stations, z0: float, z1: float, color: str, out: float = 1.0, inn: float = 0.9
) -> None:
    for s in (-1, 1):
        outer = [(s * out * h, y) for y, h in st]
        inner = [(s * inn * h, y) for y, h in reversed(st)]
        k.extrude(outer + inner, "xy", z0, z1, color)


def ports(k: Kit, st: Stations, ys: list[float], z: float, w: float, h: float, color: str) -> None:
    for y in ys:
        hw = hw_at(st, y)
        for s in (-1, 1):
            k.box(s * (hw + 0.02), y, z, 0.12, w, h, color)


def sail(k: Kit, x: float, y: float, z0: float, w: float, h: float, sag: float, color: str) -> None:
    xs = [-w / 2 + w * i / 6 for i in range(7)]
    front = [(x + px, y - sag * (1 - (2 * px / w) ** 2)) for px in xs]
    back = [(px, py + 0.14) for px, py in reversed(front)]
    k.extrude(front + back, "xy", z0, z0 + h, color)


def mast(k: Kit, y: float, z0: float, h: float, r: float, color: str = "dbrown") -> None:
    k.cyl(0, y, z0, r, h, color, seg=8, r2=r * 0.65)


def yard(k: Kit, y: float, z: float, w: float, color: str = "dbrown") -> None:
    k.cyl(-w / 2, y, z, 0.11, w, color, seg=6, axis="x")
