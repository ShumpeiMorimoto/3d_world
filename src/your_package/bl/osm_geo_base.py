from your_package.bl.osm_geo_buf import MeshBuf, quad
from your_package.bl.osm_plan_types import BuildingPlan


def settle_building(buf: MeshBuf, v0: int, t0: int, plan: BuildingPlan) -> None:
    dz = plan.floor_z
    if dz:
        buf.verts[v0:] = [(x, y, z + dz) for x, y, z in buf.verts[v0:]]
        buf.trim.verts[t0:] = [(x, y, z + dz) for x, y, z in buf.trim.verts[t0:]]
    color = plan.look.tiers[0] if plan.look.tiers else plan.wall
    n = len(plan.outline)
    for i in plan.skirt_edges:
        a, b = plan.outline[i], plan.outline[(i + 1) % n]
        quad(
            buf,
            (a[0], a[1], plan.skirt_z),
            (b[0], b[1], plan.skirt_z),
            (b[0], b[1], plan.floor_z),
            (a[0], a[1], plan.floor_z),
            color,
        )
