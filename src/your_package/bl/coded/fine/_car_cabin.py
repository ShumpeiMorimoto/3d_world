from your_package.bl.coded.fine._car_paint import Paint
from your_package.bl.coded.fine._car_shape import Shape, cabin_half, cabin_ring, lin
from your_package.bl.coded.prim import Kit


def _roof_ring(s: Shape, y: float) -> list[tuple[float, float]]:
    ring = cabin_ring(s, y)
    upper = [(x * 1.012, z + 0.014) for x, z in ring[2:9]]
    lower = [(x, z - 0.03) for x, z in reversed(ring[2:9])]
    return upper + lower


def _rail(s: Shape, y: float, sx: int, idx: int = 2) -> tuple[float, float, float]:
    x, z = cabin_ring(s, y)[idx]
    return (sx * (x + 0.012), y, z)


def pillar(k: Kit, s: Shape, y: float, sx: int, color: str, r: float = 0.028) -> None:
    ring = cabin_ring(s, y)
    path = [(sx * (x + 0.01), y, z) for x, z in ring[:4]]
    k.tube(path, r, color, seg=6)


def cabin(k: Kit, s: Shape, p: Paint, pillars: tuple[float, ...]) -> None:
    ys = list(s.cabin_ys)
    if s.glass_to is None:
        k.loft([cabin_ring(s, y) for y in ys], ys, "glass_smoke")
    else:
        g = s.glass_to
        gys = [y for y in ys if y < g - 1e-6] + [g]
        k.loft([cabin_ring(s, y) for y in gys], gys, "glass_smoke")
        pys = [g] + [y for y in ys if y > g + 1e-6]
        k.loft(
            [cabin_ring(s, y) for y in pys],
            pys,
            p.mid,
            tiers=(p.lt, p.mid, p.dk),
            split=(0.75, 0.5),
        )
    roof_ys = list(s.roof_ys) or ys[2:-2]
    k.loft([_roof_ring(s, y) for y in roof_ys], roof_ys, p.lt)
    for sx in (-1, 1):
        k.tube([_rail(s, y, sx) for y in ys], 0.024, "graphite", seg=6)
        for y in pillars:
            pillar(k, s, y, sx, p.mid)
        bx = cabin_half(s, 0.12)
        k.tube(
            [(sx * (bx + 0.006), 0.12, s.belt + 0.02), _rail(s, 0.12, sx)],
            0.034,
            "graphite",
            seg=6,
        )
        k.tube(
            [
                (sx * (cabin_half(s, y) + 0.004), y, s.belt + 0.03)
                for y in (ys[0] + 0.1, ys[len(ys) // 2], ys[-2])
            ],
            0.012,
            "silver",
            seg=6,
        )
    if s.fin_y is None:
        return
    top = lin(s.roof, s.fin_y - 0.33)
    k.box(0, s.fin_y, top + 0.012, 0.06, 0.16, 0.035, "graphite", bevel=0.012, top=(0.04, 0.08))
