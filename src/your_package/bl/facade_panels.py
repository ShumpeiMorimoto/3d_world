import random

import bmesh

from your_package.bl.facade_grid import FacePlan, floor_bounds
from your_package.bl.facade_layers import BAY_W
from your_package.bl.facade_materials import INFILL_SLOTS


def _cut(bm: bmesh.types.BMesh, co: tuple[float, float, float], no: tuple[float, float, float]):
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no)


def split_panels(bm: bmesh.types.BMesh, plan: FacePlan) -> None:
    for k in range(plan.bays + 1):
        _cut(bm, (k * BAY_W, 0.0, 0.0), (1.0, 0.0, 0.0))
    for _, top in floor_bounds(plan.floors)[:-1]:
        _cut(bm, (0.0, 0.0, top), (0.0, 0.0, 1.0))


def vary_infill(bm: bmesh.types.BMesh, plan: FacePlan, seed: int) -> None:
    bounds = floor_bounds(plan.floors)
    for f in bm.faces:
        c = f.calc_center_median()
        bay = int(c.x // BAY_W)
        floor = next((i for i, (lo, hi) in enumerate(bounds) if lo <= c.z <= hi), len(bounds) - 1)
        f.material_index = random.Random(seed * 7919 + bay * 101 + floor).choice(INFILL_SLOTS)
