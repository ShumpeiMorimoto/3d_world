from math import hypot

from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_floor import building_base
from your_package.bl.osm_plan_index import PolygonIndex, SegmentIndex
from your_package.bl.osm_plan_landmarks import LANDMARKS
from your_package.bl.osm_plan_roofbox import plan_roof_boxes
from your_package.bl.osm_plan_style import (
    BRIGHT_GLASS_SHARE,
    BRIGHT_GLASSES,
    GLASSES,
    MULL_COLORS,
    MULL_PITCHES,
    NEAR_RADIUS_M,
    PARTY_TOL_M,
    ROOFS,
    SIGNS,
    STREET_REACH_M,
    TOWER_BASES,
    TOWER_CROWNS,
    TOWER_GLASSES,
    TOWER_MULL_PITCHES,
    TOWER_MULL_W,
    TOWER_WALLS,
    WALLS,
    band_color,
    building_rng,
    classify,
    fill_height,
)
from your_package.bl.osm_plan_types import BuildingPlan, Look, Point, Role, Style
from your_package.osm.types import Building

HIDE_SLACK_M = 0.5


def edge_roles(
    outline: tuple[Point, ...], osm_id: int, polys: PolygonIndex, streets: SegmentIndex
) -> tuple[Role, ...]:
    roles: list[Role] = []
    n = len(outline)
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        if polys.edge_touch_fraction(a, b, osm_id, PARTY_TOL_M) >= 0.5:
            roles.append("party")
            continue
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (0.25, 0.5, 0.75)]
        near = min(streets.clearance(p) for p in pts)
        roles.append("street" if near <= STREET_REACH_M else "back")
    return tuple(roles)


def resolve_heights(buildings: tuple[Building, ...]) -> dict[int, tuple[float, int]]:
    out: dict[int, tuple[float, int]] = {}
    for b in buildings:
        out[b.osm_id] = fill_height(b.height_m, b.levels, building_rng(b.osm_id))
    return out


def hidden_parts(
    buildings: tuple[Building, ...], heights: dict[int, tuple[float, int]]
) -> set[int]:
    mains = PolygonIndex([(b.osm_id, b.outline) for b in buildings if not b.is_part])
    hidden: set[int] = set()
    for b in buildings:
        if not b.is_part:
            continue
        parent = mains.containing(b.centroid)
        if parent is not None and heights[b.osm_id][0] <= heights[parent][0] + HIDE_SLACK_M:
            hidden.add(b.osm_id)
    return hidden


def plan_building(
    b: Building,
    height: float,
    floors: int,
    drawn: bool,
    polys: PolygonIndex,
    streets: SegmentIndex,
    origin: Point,
    ground: Ground = FLAT,
) -> BuildingPlan:
    rng = building_rng(b.osm_id)
    rng.randint(0, 1)
    style: Style = classify(height, b.area_m2)
    wall = rng.choice(TOWER_WALLS if style == "tower" else WALLS)
    if style == "tower":
        glass = rng.choice(TOWER_GLASSES)
    elif rng.random() < BRIGHT_GLASS_SHARE:
        glass = rng.choice(BRIGHT_GLASSES)
    else:
        glass = rng.choice(GLASSES)
    roof = rng.choice(ROOFS)
    signs = tuple(rng.sample(SIGNS, 5))
    look = Look(
        mull_pitch=rng.choice(MULL_PITCHES),
        mull_color=rng.choice(MULL_COLORS),
        spandrel_step=rng.choice((1, 2, 3)),
    )
    if style == "tower":
        look = Look(
            mull_pitch=rng.choice(TOWER_MULL_PITCHES),
            mull_w=TOWER_MULL_W,
            mull_color=band_color(wall),
            spandrel_step=2 + look.spandrel_step,
            base=rng.choice(TOWER_BASES),
            crown=rng.choice([c for c in TOWER_CROWNS if c != wall]),
        )
    mark = LANDMARKS.get(b.name) if b.name else None
    if mark is not None:
        style, wall, glass, roof, look = mark.style, mark.wall, mark.glass, mark.roof, mark.look
    roles = edge_roles(b.outline, b.osm_id, polys, streets)
    floor_z, skirt_z, skirt_edges = building_base(b.outline, roles, ground)
    return BuildingPlan(
        osm_id=b.osm_id,
        seed=b.osm_id,
        outline=b.outline,
        height=height,
        floors=floors,
        style=style,
        wall=wall,
        glass=glass,
        roof=roof,
        signs=signs,
        roles=roles,
        near=hypot(b.centroid[0] - origin[0], b.centroid[1] - origin[1]) <= NEAR_RADIUS_M,
        drawn=drawn,
        roof_boxes=plan_roof_boxes(b.outline, style, b.area_m2, rng),
        name=b.name,
        look=look,
        landmark=mark is not None,
        floor_z=floor_z,
        skirt_z=skirt_z,
        skirt_edges=skirt_edges,
    )
