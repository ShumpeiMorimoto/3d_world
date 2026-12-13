from dataclasses import dataclass

from your_package.bl.building_props_plan import (
    Awning,
    Blade,
    Downspout,
    plan_attachments,
    plan_building_items,
)
from your_package.bl.facade_block import BUILDINGS, faces
from your_package.bl.footprint import Box, corners, distance, overlaps
from your_package.bl.prop_item import Item, Wall, wall_of
from your_package.bl.street_furniture_plan import plan_street_furniture
from your_package.bl.street_plan import Rect, plan_street

LANE_SOUTH = Box(0.0, -1.75, 0.0, 130.0, 1.5)
LANE_EAST = Box(26.0, 8.0, 0.0, 1.5, 15.0)
DOOR_CORRIDOR = (1.8, 2.5)
KEEP_CLEAR_BAND = 2.0


@dataclass(frozen=True)
class PropPlan:
    items: tuple[Item, ...]
    spouts: tuple[Downspout, ...]
    blades: tuple[Blade, ...]
    awnings: tuple[Awning, ...]


def all_walls() -> list[Wall]:
    return [wall_of(spec.name, f) for spec in BUILDINGS for f in faces(spec)]


def door_corridors(walls: list[Wall]) -> list[Box]:
    out: list[Box] = []
    for w in walls:
        for i, kind in enumerate(w.ground):
            if kind in ("entrance", "shop_door"):
                x, y = w.point(w.bay_center_u(i), DOOR_CORRIDOR[1] / 2)
                out.append(Box(x, y, w.rot_deg, DOOR_CORRIDOR[0], DOOR_CORRIDOR[1]))
    return out


def building_rects() -> list[Rect]:
    return [Rect(s.x0, 0.0, s.x1, s.depth) for s in BUILDINGS]


def _inside(item: Item, rects: list[Rect]) -> bool:
    return any(all(r.contains(*p) for p in corners(item.box)) for r in rects)


def _hits_rect(item: Item, rects: list[Rect]) -> bool:
    return any(overlaps(item.box, Box(r.cx, r.cy, 0.0, r.w, r.d)) for r in rects)


def _in_lane(it: Item) -> bool:
    return overlaps(it.box, LANE_SOUTH) or overlaps(it.box, LANE_EAST)


def _accept(
    items: list[Item], walls: list[Wall], keep_clear: list[tuple[float, float]]
) -> list[Item]:
    street = plan_street()
    walks = list(street.paves)
    ys0, ys1 = street.south_road_y
    xe0, xe1 = street.east_road_x
    road = [Rect(-60.0, ys0, 90.0, ys1), Rect(xe0, ys1, xe1, 60.0)]
    blocks = building_rects()
    corridors = door_corridors(walls)
    taken: list[Item] = []
    for it in items:
        if it.level != "ground":
            taken.append(it)
            continue
        if not _inside(it, road if it.surface == "road" else walks):
            continue
        if _hits_rect(it, blocks):
            continue
        if any(distance(px, py, it.box) < KEEP_CLEAR_BAND for px, py in keep_clear):
            continue
        if it.surface == "walk" and it.kind != "bollard" and _in_lane(it):
            continue
        if any(overlaps(it.box, c) for c in corridors):
            continue
        if any(t.level == "ground" and overlaps(it.box, t.box, 0.1) for t in taken):
            continue
        taken.append(it)
    return taken


def plan_props(seed: int, keep_clear: list[tuple[float, float]]) -> PropPlan:
    walls = all_walls()
    floors = {s.name: s.floors for s in BUILDINGS}
    south = [w for w in walls if w.name == "south"]
    items = plan_street_furniture(seed, south, keep_clear)
    items += plan_building_items(walls, floors, seed + 7)
    spouts, blades, awnings = plan_attachments(walls, floors, seed + 7)
    return PropPlan(
        tuple(_accept(items, walls, keep_clear)), tuple(spouts), tuple(blades), tuple(awnings)
    )
