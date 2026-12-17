from dataclasses import dataclass

Point = tuple[float, float]


@dataclass(frozen=True, slots=True)
class Building:
    osm_id: int
    outline: tuple[Point, ...]
    height_m: float | None
    levels: float | None
    name: str | None
    kind: str
    area_m2: float
    centroid: Point
    is_part: bool = False


@dataclass(frozen=True, slots=True)
class Road:
    osm_id: int
    points: tuple[Point, ...]
    highway: str
    width_m: float
    bridge: bool
    tunnel: bool
    layer: int
    name: str | None
    oneway: bool
    is_pedestrian: bool


@dataclass(frozen=True, slots=True)
class Rail:
    osm_id: int
    points: tuple[Point, ...]
    railway: str
    bridge: bool
    tunnel: bool
    layer: int
    name: str | None


@dataclass(frozen=True, slots=True)
class Crossing:
    osm_id: int
    kind: str
    points: tuple[Point, ...]


@dataclass(frozen=True, slots=True)
class Poi:
    osm_id: int
    kind: str
    point: Point
    name: str | None = None


@dataclass(frozen=True, slots=True)
class OsmData:
    half_m: float
    buildings: tuple[Building, ...]
    roads: tuple[Road, ...]
    rails: tuple[Rail, ...]
    crossings: tuple[Crossing, ...]
    pois: tuple[Poi, ...] = ()
