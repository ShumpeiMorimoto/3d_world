import random
from dataclasses import dataclass

from your_package.bl.osm_geo_buf import MeshBuf, quad
from your_package.bl.osm_plan_types import BuildingPlan, Role

DECAL = 0.04
DECAL2 = 0.08
DECAL3 = 0.14
CORNICE_H = 0.35


@dataclass(slots=True)
class Edge:
    buf: MeshBuf
    plan: BuildingPlan
    ax: float
    ay: float
    dx: float
    dy: float
    length: float
    role: Role
    rng: random.Random
    roof_z: float
    top: float

    @property
    def near(self) -> bool:
        return self.plan.near

    def rect(self, u0: float, u1: float, z0: float, z1: float, off: float, color: str) -> None:
        if u1 - u0 < 0.02 or z1 - z0 < 0.02:
            return
        nx, ny = self.dy, -self.dx
        pts = []
        for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1)):
            pts.append((self.ax + self.dx * u + nx * off, self.ay + self.dy * u + ny * off, z))
        quad(self.buf, pts[0], pts[1], pts[2], pts[3], color)


GROUND_H = 3.6


def floor_split(e: Edge) -> tuple[float, float, int]:
    n = e.plan.floors
    g = GROUND_H if n > 1 and e.roof_z > GROUND_H + 2.4 else e.roof_z
    upper = max(0, n - 1) if g < e.roof_z else 0
    fh = (e.roof_z - g) / upper if upper else 0.0
    return g, fh, upper
