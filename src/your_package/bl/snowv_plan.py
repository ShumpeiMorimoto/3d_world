import random
from dataclasses import dataclass

from your_package.bl import snowv_dress, snowv_nature, snowv_village
from your_package.bl.height_pads import PadMap
from your_package.bl.layout_core import Layout
from your_package.bl.snowv_ropeway import Ropeway, plan_ropeway
from your_package.bl.snowv_terrain import BANK_HALF, SEED, SIZE, raw_height, river_dist, spine
from your_package.bl.snowv_types import SIZES, SOLID, TREES, Item

Rect = tuple[float, float, float, float, float]
Trail = snowv_village.Trail
FOREST = 1000


@dataclass
class Plan:
    items: list[Item]
    heights: PadMap
    houses: list[Item]
    worn: list[Rect]
    trails: list[Trail]
    yards: list[Rect]
    tree_spots: list[tuple[float, float, float]]
    ropeway: Ropeway
    start: tuple[float, float, float]
    plaza: tuple[float, float]
    bridges: list[Item]

    def z_of(self, it: Item) -> float:
        return it.z if it.z is not None else self.heights(it.x, it.y) + it.dz


def _forbid(x: float, y: float) -> bool:
    return river_dist(x, y) < BANK_HALF + 1.0 or abs(x) > SIZE / 2 - 8 or abs(y) > SIZE / 2 - 8


def _door_trails(houses: list[Item]) -> list[Trail]:
    out: list[Trail] = []
    for h in houses:
        d = SIZES[h.name][1]
        dx, dy = h.at(d / 2 + 0.6, 0.0)
        sx, sy = spine(dy)
        out.append((dx, dy, sx, sy, 0.95))
    return out


def plan_snow(seed: int = SEED) -> Plan:
    rng = random.Random(seed)
    lay: Layout[Item] = Layout(PadMap(raw_height), SOLID, _forbid)
    c = snowv_village.plaza(lay)
    inn = snowv_village.inn(lay, c)
    stone, y_stone = snowv_village.bridge(lay, "bridge_stone", -14.0, 24.0)
    plank, y_plank = snowv_village.bridge(lay, "bridge_plank", -64.0, -34.0)
    station = snowv_village.station_site(lay, rng)
    assert station is not None
    rope = plan_ropeway(lay, station)
    chapel = snowv_village.chapel(lay, rng)
    assert chapel is not None
    tower = snowv_village.bell_tower(lay, rng)
    queue = list(snowv_village.HOUSE_QUEUE)
    rng.shuffle(queue)
    houses = [inn, *snowv_village.street_houses(lay, rng, queue)]
    houses += snowv_village.west_cabins(lay, rng, y_plank)
    houses += snowv_village.west_cabins(lay, rng, y_stone + 25.0)
    houses += snowv_dress.woodsheds(lay, rng, houses)
    for h in houses:
        snowv_dress.dress_house(lay, rng, h)
    plaza_box = lay.no_go.pop(0)
    snowv_dress.plaza_dress(lay, rng, c)
    lay.no_go.insert(0, plaza_box)
    snowv_dress.vehicles(lay, rng, houses)
    snowv_dress.road_lights(lay, rng)
    snowv_dress.roadside(lay, rng)
    snowv_dress.wayposts(lay, rng, [y_stone, y_plank])
    snowv_dress.sign_gate(lay)
    snowv_dress.fences(lay, rng, houses)
    snowv_dress.chapel_walls(lay, chapel[0])
    snowv_nature.cliffs(lay, rng)
    snowv_nature.slope_rocks(lay, rng)
    snowv_nature.river_life(lay, rng)
    snowv_nature.village_trees(lay, rng)
    snowv_nature.forest(lay, rng, FOREST)
    snowv_nature.peaks(lay, rng)
    gondolas = rope.gondolas
    lay.items.extend(gondolas)
    heights = PadMap(raw_height, lay.pads)
    buildings = [h for h in houses if h.name in SOLID and not h.name.startswith("wood")]
    worn = [(b.x, b.y, b.rot_deg, b.box.w + 3.0, b.box.d + 3.0) for b in buildings]
    worn.append((chapel[0].x, chapel[0].y, chapel[0].rot_deg, 12.0, 17.0))
    worn.append((station.x, station.y, station.rot_deg, 14.0, 14.0))
    trails = snowv_village.spine_trails() + _door_trails(buildings)
    for br, yb in ((stone, y_stone), (plank, y_plank)):
        sx, sy = spine(yb)
        trails.append((sx, sy, br.x, br.y, 1.3))
    ch = chapel[0]
    sx, sy = spine(ch.y)
    trails.append(
        (
            ch.at(SIZES["chapel"][1] / 2 + 3.4, 0.0)[0],
            ch.at(SIZES["chapel"][1] / 2 + 3.4, 0.0)[1],
            sx,
            sy,
            1.2,
        )
    )
    if tower is not None:
        tx, ty = tower.at(SIZES["bell_tower"][1] / 2 + 0.6, 0.0)
        sx, sy = spine(ty)
        trails.append((tx, ty, sx, sy, 1.1))
    sx, sy = spine(station.y)
    trails.append((station.x - 7.0, station.y, sx, sy, 1.5))
    yards: list[Rect] = [(c[0], c[1], 0.0, 15.0, 15.0)]
    spots = [(i.x, i.y, SIZES[i.name][0] * 0.5) for i in lay.items if i.name in TREES]
    sp = spine(-80.0)
    start = (sp[0], sp[1], heights(sp[0], sp[1]))
    return Plan(
        lay.items, heights, houses, worn, trails, yards, spots, rope, start, c, [stone, plank]
    )
