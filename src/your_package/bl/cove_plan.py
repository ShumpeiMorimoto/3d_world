from dataclasses import dataclass

from your_package.bl import cove_dress, cove_fort, cove_nature, cove_pier, cove_village
from your_package.bl.cove_heights import HeightMap, Pad
from your_package.bl.cove_place import Layout, rng_for
from your_package.bl.cove_terrain import SEED
from your_package.bl.cove_types import Item


@dataclass
class Plan:
    items: list[Item]
    pads: list[Pad]
    heights: HeightMap
    buildings: list[Item]
    worn: list[tuple[float, float, float, float, float]]
    trails: list[tuple[float, float, float, float, float]]
    start: tuple[float, float, float]
    yards: list[tuple[float, float, float, float, float]]

    def z_of(self, it: Item) -> float:
        return it.z if it.z is not None else self.heights(it.x, it.y) + it.dz


def plan_cove(seed: int = SEED) -> Plan:
    lay = Layout(HeightMap(seed=seed))
    y_land = cove_pier.plan_pier(lay)
    cove_pier.plan_boats(lay)
    cove_pier.plan_wreck(lay)
    buildings = cove_village.plan_buildings(lay, rng_for(seed, 1))
    crane_y = cove_pier.shore_y(lay, -13.0, 0.4) + 1.0
    crane = Item("crane", -13.0, round(crane_y, 2), 0.0)
    lay.add(crane, Pad(crane.x, crane.y - 0.5, 5.6, 9.2, 0.0, 0.9, blend=2.5))
    cove_dress.dress_buildings(lay, buildings, rng_for(seed, 2))
    cove_dress.pier_landing(lay, y_land, rng_for(seed, 3))
    cove_dress.beach_gear(lay, rng_for(seed, 4))
    cx, cy, _ = cove_fort.plan_fort(lay)
    cove_fort.plan_lighthouse(lay)
    top = cove_fort.plan_stairs(lay)
    cove_fort.plan_bridge(lay, top, (cx, cy))
    cove_nature.sea_rocks(lay, rng_for(seed, 5))
    cove_nature.cliff_blocks(lay, rng_for(seed, 6))
    cove_nature.land_rocks(lay, rng_for(seed, 7))
    cove_nature.shallow_rocks(lay, rng_for(seed, 8))
    cove_nature.plants(lay, rng_for(seed, 9))
    heights = HeightMap(lay.pads, seed)
    worn = [(b.x, b.y, b.rot_deg, b.w + 1.0, b.d + 1.0) for b in (i.box for i in buildings)]
    stair_top = top
    gate = next(i for i in lay.items if i.name == "fort_gate")
    bridge = next(i for i in lay.items if i.name == "bridge_wood")
    trails = [
        (0.0, y_land + 1.0, 0.0, cove_village.CORRIDOR_Y[1], 1.7),
        (stair_top[0], stair_top[1], bridge.x, bridge.y, 1.2),
        (bridge.x, bridge.y, gate.x, gate.y, 1.2),
    ]
    start = (0.0, y_land + 5.0, heights(0.0, y_land + 5.0))
    return Plan(lay.items, lay.pads, heights, buildings, worn, trails, start, lay.yards)
