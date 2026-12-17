from dataclasses import dataclass

BUILD_SCALE = 8.0
FRONT_DEG = -90.0


@dataclass(frozen=True)
class Spec:
    name: str
    w: float
    d: float
    h: float
    front_deg: float = FRONT_DEG


_RAW = {
    "building-a": (0.88, 0.94, 1.29),
    "building-b": (0.97, 0.94, 1.29),
    "building-c": (0.88, 1.09, 0.89),
    "building-d": (0.84, 0.90, 1.29),
    "building-e": (1.64, 1.01, 0.89),
    "building-f": (0.84, 1.03, 1.69),
    "building-g": (0.97, 0.92, 1.69),
    "building-h": (0.88, 1.01, 1.29),
    "building-i": (1.24, 1.30, 1.68),
    "building-j": (2.08, 1.34, 1.69),
    "building-k": (2.08, 0.94, 1.47),
    "building-l": (1.37, 1.40, 2.27),
    "building-m": (1.24, 1.24, 3.15),
    "building-n": (2.32, 1.82, 2.48),
    "building-skyscraper-a": (1.36, 1.36, 2.88),
    "building-skyscraper-b": (1.36, 1.36, 4.48),
    "building-skyscraper-c": (1.28, 1.39, 4.08),
    "building-skyscraper-d": (1.28, 1.39, 5.47),
    "building-skyscraper-e": (1.29, 1.24, 4.08),
}


def spec(name: str, scale: float = BUILD_SCALE) -> Spec:
    w, d, h = _RAW[name]
    return Spec(name, w * scale, d * scale, h * scale)


STREET_POOL = tuple(
    spec(n)
    for n in (
        "building-a",
        "building-b",
        "building-c",
        "building-d",
        "building-e",
        "building-f",
        "building-g",
        "building-h",
        "building-i",
        "building-j",
        "building-k",
        "building-l",
        "building-n",
        "building-skyscraper-a",
    )
)
WALL_NEAR_POOL = tuple(
    spec(n)
    for n in (
        "building-l",
        "building-m",
        "building-n",
        "building-skyscraper-a",
        "building-skyscraper-c",
        "building-skyscraper-e",
    )
)
WALL_FAR_POOL = tuple(
    spec(n)
    for n in (
        "building-skyscraper-b",
        "building-skyscraper-c",
        "building-skyscraper-d",
        "building-skyscraper-e",
        "building-m",
    )
)
