from your_package.bl.osm_geo_buf import ChunkedBuf
from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_style import GROUND_COLOR

GROUND_HALF_M = 1500.0
TWIST_SPLIT_M = 0.004


def build_terrain(ground: Ground, out: ChunkedBuf) -> None:
    h = GROUND_HALF_M
    f = ground.field
    if f is None:
        out.at(0.0, 0.0).poly(
            [(-h, -h, 0.0), (h, -h, 0.0), (h, h, 0.0), (-h, h, 0.0)], GROUND_COLOR
        )
        return
    xs = [f.x0 + i * f.step for i in range(f.nx)]
    ys = [f.y0 + j * f.step for j in range(f.ny)]
    cols = [-h, *xs, h]
    rows = [-h, *ys, h]
    ci = [0, *range(f.nx), f.nx - 1]
    rj = [0, *range(f.ny), f.ny - 1]
    for j in range(len(rows) - 1):
        for i in range(len(cols) - 1):
            x0, x1, y0, y1 = cols[i], cols[i + 1], rows[j], rows[j + 1]
            corners = [(x0, y0, ci[i], rj[j]), (x1, y0, ci[i + 1], rj[j])]
            corners += [(x1, y1, ci[i + 1], rj[j + 1]), (x0, y1, ci[i], rj[j + 1])]
            pts = [(x, y, f.node(a, b)) for x, y, a, b in corners]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            buf = out.at(cx, cy)
            twist = abs(pts[0][2] - pts[1][2] + pts[2][2] - pts[3][2]) / 4
            if twist <= TWIST_SPLIT_M:
                buf.poly(pts, GROUND_COLOR)
                continue
            mid = (cx, cy, ground(cx, cy))
            for k in range(4):
                buf.poly([pts[k], pts[(k + 1) % 4], mid], GROUND_COLOR)
