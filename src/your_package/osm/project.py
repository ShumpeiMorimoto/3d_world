from math import cos, radians

from your_package.osm.areas import M_PER_DEG, Area

Point = tuple[float, float]


class Projector:
    def __init__(self, area: Area) -> None:
        self._lat = area.lat
        self._lon = area.lon
        self._kx = M_PER_DEG * cos(radians(area.lat))

    def to_local(self, lat: float, lon: float) -> Point:
        """x = east metres, y = north metres, origin = area centre."""
        return ((lon - self._lon) * self._kx, (lat - self._lat) * M_PER_DEG)

    def to_geo(self, x: float, y: float) -> Point:
        """(lat, lon) of a local point; inverse of to_local."""
        return (self._lat + y / M_PER_DEG, self._lon + x / self._kx)
