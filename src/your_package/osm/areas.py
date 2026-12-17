from dataclasses import dataclass
from math import cos, radians

EARTH_RADIUS_M = 6371000.0
M_PER_DEG = EARTH_RADIUS_M * 3.141592653589793 / 180.0


@dataclass(frozen=True, slots=True)
class Area:
    name: str
    lat: float
    lon: float
    half_m: float

    def bbox(self) -> tuple[float, float, float, float]:
        """(south, west, north, east) in degrees."""
        dlat = self.half_m / M_PER_DEG
        dlon = self.half_m / (M_PER_DEG * cos(radians(self.lat)))
        return (self.lat - dlat, self.lon - dlon, self.lat + dlat, self.lon + dlon)


AREAS: dict[str, Area] = {
    "shibuya": Area("shibuya", 35.6595, 139.7005, 350.0),
}


def get_area(name: str) -> Area:
    if name not in AREAS:
        raise KeyError(f"unknown area {name!r}; available: {', '.join(sorted(AREAS))}")
    return AREAS[name]
