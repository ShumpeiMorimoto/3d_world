import random
from math import hypot

from your_package.bl.osm_geo_base import settle_building
from your_package.bl.osm_geo_buf import MeshBuf, box
from your_package.bl.osm_geo_edge import Edge
from your_package.bl.osm_geo_facade import FACADES
from your_package.bl.osm_geo_shop import MIN_SHOP_M, service_front, shopfront
from your_package.bl.osm_geo_trim_facade import trim_applies, trim_walls
from your_package.bl.osm_plan_style import PARAPET_M
from your_package.bl.osm_plan_types import BuildingPlan


def build_building(plan: BuildingPlan, buf: MeshBuf) -> None:
    v0, t0 = len(buf.verts), len(buf.trim.verts)
    pts = plan.outline
    n = len(pts)
    parapet = min(PARAPET_M, plan.height * 0.2)
    roof_z = plan.height - parapet
    facade = FACADES[plan.style]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        length = hypot(b[0] - a[0], b[1] - a[1])
        if length < 0.05:
            continue
        e = Edge(
            buf,
            plan,
            a[0],
            a[1],
            (b[0] - a[0]) / length,
            (b[1] - a[1]) / length,
            length,
            plan.roles[i],
            random.Random(plan.seed * 131 + i),
            roof_z,
            plan.height,
        )
        if plan.style == "tower":
            pass
        elif trim_applies(plan) and e.role != "party":
            trim_walls(e)
        else:
            tiers = plan.look.tiers or (plan.wall,)
            for k, color in enumerate(tiers):
                e.rect(
                    0.0,
                    length,
                    plan.height * k / len(tiers),
                    plan.height * (k + 1) / len(tiers),
                    0.0,
                    color,
                )
        if e.role == "party" and plan.style != "tower":
            continue
        facade(e)
        if e.role == "street" and length >= MIN_SHOP_M:
            shopfront(e)
        elif e.role == "back" or length >= 2.5:
            service_front(e)
    buf.poly([(x, y, roof_z) for x, y in pts], plan.roof)
    if plan.near or plan.style == "tower":
        for rb in plan.roof_boxes:
            box(buf, rb.x, rb.y, rb.w, rb.d, roof_z, rb.h, rb.top, rb.side)
    settle_building(buf, v0, t0, plan)
