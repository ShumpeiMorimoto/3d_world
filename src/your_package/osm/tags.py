import re

_NUM = re.compile(r"^\s*(-?\d+(?:[.,]\d+)?)")

HIGHWAY_WIDTH_M: dict[str, float] = {
    "motorway": 14.0,
    "trunk": 12.0,
    "primary": 12.0,
    "secondary": 10.0,
    "tertiary": 8.0,
    "motorway_link": 6.0,
    "trunk_link": 6.0,
    "primary_link": 6.0,
    "secondary_link": 6.0,
    "tertiary_link": 6.0,
    "unclassified": 6.0,
    "residential": 6.0,
    "living_street": 5.0,
    "service": 4.0,
    "pedestrian": 6.0,
    "footway": 2.5,
    "cycleway": 2.5,
    "path": 2.0,
    "steps": 2.0,
    "corridor": 3.0,
}
DEFAULT_WIDTH_M = 4.0
LANE_WIDTH_M = 3.2
LEVEL_HEIGHT_M = 3.5
ROOF_ALLOWANCE_M = 1.0
PEDESTRIAN_HIGHWAYS = frozenset({"pedestrian", "footway", "steps"})


def parse_number(value: str | None) -> float | None:
    if value is None:
        return None
    m = _NUM.match(value)
    return float(m.group(1).replace(",", ".")) if m else None


def building_height(tags: dict[str, str]) -> tuple[float | None, float | None]:
    """(height_m, levels): height tag, else levels * 3.5 + 1.0, else None."""
    levels = parse_number(tags.get("building:levels"))
    height = parse_number(tags.get("height"))
    if height is None and levels is not None:
        height = levels * LEVEL_HEIGHT_M + ROOF_ALLOWANCE_M
    return height, levels


def road_width(tags: dict[str, str]) -> float:
    width = parse_number(tags.get("width"))
    if width is not None and width > 0:
        return width
    lanes = parse_number(tags.get("lanes"))
    if lanes is not None and lanes > 0:
        return lanes * LANE_WIDTH_M
    return HIGHWAY_WIDTH_M.get(tags.get("highway", ""), DEFAULT_WIDTH_M)


def is_flag(value: str | None) -> bool:
    return value is not None and value != "no"


def layer_of(tags: dict[str, str]) -> int:
    v = parse_number(tags.get("layer"))
    return int(v) if v is not None else 0


def name_of(tags: dict[str, str]) -> str | None:
    return tags.get("name") or tags.get("name:ja") or tags.get("name:en")


POI_TAGS: tuple[tuple[str, str, str], ...] = (
    ("railway", "subway_entrance", "subway_entrance"),
    ("natural", "tree", "tree"),
    ("highway", "street_lamp", "street_lamp"),
    ("amenity", "police", "police"),
    ("amenity", "vending_machine", "vending_machine"),
    ("amenity", "bench", "bench"),
    ("tourism", "artwork", "artwork"),
    ("barrier", "bollard", "bollard"),
)


def poi_kind(tags: dict[str, str]) -> str | None:
    for key, value, kind in POI_TAGS:
        if tags.get(key) == value:
            return kind
    return None
