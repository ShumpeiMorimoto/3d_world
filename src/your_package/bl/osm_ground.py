from dataclasses import dataclass

from your_package.osm.elev_field import HeightField


@dataclass(frozen=True, slots=True)
class Ground:
    field: HeightField | None = None

    def __call__(self, x: float, y: float) -> float:
        return 0.0 if self.field is None else self.field.at(x, y)

    @property
    def flat(self) -> bool:
        return self.field is None


FLAT = Ground()
