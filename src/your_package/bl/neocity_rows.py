from dataclasses import dataclass

from your_package.bl import neocity_layout as lay


@dataclass(frozen=True)
class Row:
    name: str
    axis: str
    line: float
    lo: float
    hi: float
    rot: float
    inward: float
    pool: str = "street"
    street: bool = True

    def centre(self, along: float, across: float) -> tuple[float, float]:
        return (along, across) if self.axis == "x" else (across, along)


def _cross_rows() -> list[Row]:
    out: list[Row] = []
    off = lay.CROSS_HALF + lay.CROSS_WALK + 0.5
    for cx in lay.CROSS_X:
        for tag, lo, hi in (("n", lay.FRONT, lay.CROSS_END), ("s", -lay.CROSS_END, -lay.FRONT)):
            out.append(Row(f"x{cx:+.0f}{tag}w", "y", cx - off, lo, hi, 90.0, -1.0))
            out.append(Row(f"x{cx:+.0f}{tag}e", "y", cx + off, lo, hi, -90.0, 1.0))
    return out


STREET_ROWS = [
    Row("avN", "x", lay.FRONT, lay.X_W, lay.X_E, 0.0, 1.0),
    Row("avS", "x", -lay.FRONT, lay.X_W, lay.X_E, 180.0, -1.0),
    Row("plazaW", "y", lay.PLAZA.x0 - 0.5, lay.PLAZA.y0, lay.PLAZA.y1 - 1.0, 90.0, -1.0),
    Row("plazaE", "y", lay.PLAZA.x1 + 0.5, lay.PLAZA.y0, lay.PLAZA.y1 - 1.0, -90.0, 1.0),
    *_cross_rows(),
]
OUTER_ROWS = [
    Row("outN", "x", 31.0, -150.0, 150.0, 0.0, 1.0, "tower", False),
    Row("outS", "x", -34.0, -150.0, 150.0, 180.0, -1.0, "tower", False),
    Row("outW", "y", lay.X_W, -62.0, 56.0, 90.0, -1.0, "tower", False),
    Row("outE", "y", lay.X_E, -62.0, 56.0, -90.0, 1.0, "tower", False),
    Row("skyN", "x", 84.0, -150.0, 150.0, 0.0, 1.0, "tower", False),
    Row("skyS", "x", -96.0, -150.0, 150.0, 180.0, -1.0, "tower", False),
    Row("skyW", "y", -122.0, -96.0, 84.0, 90.0, -1.0, "tower", False),
    Row("skyE", "y", 124.0, -96.0, 84.0, -90.0, 1.0, "tower", False),
]


def frontage_slots(row: Row, step: float, inset: float) -> list[tuple[float, float]]:
    n = int((row.hi - row.lo) / step)
    across = row.line - row.inward * inset
    return [row.centre(row.lo + step * (i + 0.5), across) for i in range(n)]
