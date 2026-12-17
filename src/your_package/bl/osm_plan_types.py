from dataclasses import dataclass
from typing import Literal

Point = tuple[float, float]
Style = Literal["zakkyo", "tower", "commercial", "low_roof", "panel"]
Role = Literal["street", "party", "back"]
RoadKind = Literal["car", "walk"]


@dataclass(frozen=True, slots=True)
class RoofBox:
    x: float
    y: float
    w: float
    d: float
    h: float
    top: str
    side: str


@dataclass(frozen=True, slots=True)
class Look:
    tiers: tuple[str, ...] = ()
    mull_pitch: float = 1.8
    mull_w: float = 0.16
    mull_color: str = "pearl"
    spandrel: str | None = None
    spandrel_step: int = 1
    base: str = "stone"
    crown: str = "graphite"
    parapet: float = 0.0


@dataclass(frozen=True, slots=True)
class Attach:
    name: str
    x: float
    y: float
    z: float
    rot_deg: float
    scale: float = 1.0
    anchor: int | None = None
    fixed: bool = False
    span: float = 0.0
    along_x: bool = False
    tilt_x_deg: float = 0.0
    tilt_y_deg: float = 0.0


@dataclass(frozen=True, slots=True)
class BuildingPlan:
    osm_id: int
    seed: int
    outline: tuple[Point, ...]
    height: float
    floors: int
    style: Style
    wall: str
    glass: str
    roof: str
    signs: tuple[str, ...]
    roles: tuple[Role, ...]
    near: bool
    drawn: bool
    roof_boxes: tuple[RoofBox, ...]
    name: str | None = None
    look: Look = Look()
    landmark: bool = False
    floor_z: float = 0.0
    skirt_z: float = 0.0
    skirt_edges: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class RoadPlan:
    osm_id: int
    points: tuple[Point, ...]
    width: float
    kind: RoadKind
    highway: str


@dataclass(frozen=True, slots=True)
class LineDash:
    x0: float
    y0: float
    x1: float
    y1: float
    width: float


@dataclass(frozen=True, slots=True)
class CrossingPlan:
    x: float
    y: float
    angle_deg: float
    length: float
    width: float
    source: str


@dataclass(frozen=True, slots=True)
class Viaduct:
    kind: str
    points: tuple[Point, ...]
    width: float
    z: float
    gaps: tuple[tuple[float, float], ...] = ()
    halves: tuple[float, ...] = ()
    tracks: tuple[tuple[Point, ...], ...] = ()
    caps: tuple[bool, bool] = (True, True)
    zs: tuple[float, ...] = ()
    mode: Literal["open", "retain"] = "open"
    portal: tuple[bool, bool] = (False, False)


@dataclass(frozen=True, slots=True)
class OsmPlan:
    buildings: tuple[BuildingPlan, ...]
    roads: tuple[RoadPlan, ...]
    lines: tuple[LineDash, ...]
    crossings: tuple[CrossingPlan, ...]
    elevated: tuple[RoadPlan, ...]
    curbs: tuple[LineDash, ...] = ()
    attachments: tuple[Attach, ...] = ()
    viaducts: tuple[Viaduct, ...] = ()
