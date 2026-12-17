import json
from dataclasses import dataclass
from math import floor, isnan
from pathlib import Path


@dataclass(frozen=True, slots=True)
class HeightField:
    """Row-major grid; node (i, j) is at (x0 + i*step, y0 + j*step) metres, y north."""

    x0: float
    y0: float
    step: float
    nx: int
    ny: int
    values: tuple[float, ...]

    def __post_init__(self) -> None:
        if self.nx < 2 or self.ny < 2 or self.step <= 0:
            raise ValueError("grid needs at least 2x2 nodes and a positive step")
        if len(self.values) != self.nx * self.ny:
            raise ValueError("values length does not match nx*ny")
        if any(isnan(v) for v in self.values):
            raise ValueError("height field must not contain NaN")

    def node(self, i: int, j: int) -> float:
        return self.values[j * self.nx + i]

    def contains(self, x: float, y: float) -> bool:
        return (
            self.x0 <= x <= self.x0 + (self.nx - 1) * self.step
            and self.y0 <= y <= self.y0 + (self.ny - 1) * self.step
        )

    def at(self, x: float, y: float) -> float:
        """Bilinear height in metres; outside the grid the nearest edge value is used."""
        fx = min(max((x - self.x0) / self.step, 0.0), self.nx - 1.0)
        fy = min(max((y - self.y0) / self.step, 0.0), self.ny - 1.0)
        i = min(floor(fx), self.nx - 2)
        j = min(floor(fy), self.ny - 2)
        tx, ty = fx - i, fy - j
        a = self.node(i, j) * (1 - tx) + self.node(i + 1, j) * tx
        b = self.node(i, j + 1) * (1 - tx) + self.node(i + 1, j + 1) * tx
        return a * (1 - ty) + b * ty

    def save(self, path: Path, meta: dict[str, str | float | int]) -> None:
        doc = {
            "x0": self.x0,
            "y0": self.y0,
            "step": self.step,
            "nx": self.nx,
            "ny": self.ny,
            "meta": meta,
            "values": [round(v, 3) for v in self.values],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc), encoding="utf-8", newline="\n")

    @staticmethod
    def load(path: Path) -> tuple["HeightField", dict[str, str | float | int]]:
        doc = json.loads(path.read_text(encoding="utf-8"))
        field = HeightField(
            float(doc["x0"]),
            float(doc["y0"]),
            float(doc["step"]),
            int(doc["nx"]),
            int(doc["ny"]),
            tuple(float(v) for v in doc["values"]),
        )
        return field, dict(doc["meta"])
