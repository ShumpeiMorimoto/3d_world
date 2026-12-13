from dataclasses import dataclass

Tex = tuple[str, float]
Tint = tuple[float, float, float]


@dataclass(frozen=True)
class Style:
    name: str
    wall: Tex
    wall_tint: Tint | None
    infill: Tex
    infill_tint: Tint | None
    accent: Tex
    accent_tint: Tint | None
    frame_tint: Tint


MAIN_STYLE = Style(
    "main",
    ("concrete_wall_008", 2.71),
    None,
    ("concrete_wall_008", 2.71),
    (0.80, 0.82, 0.86),
    ("rectangular_facade_tiles", 2.0),
    None,
    (0.16, 0.17, 0.19),
)
BRICK_STYLE = Style(
    "brick",
    ("plastered_wall_02", 2.0),
    (0.95, 0.93, 0.88),
    ("brick_wall_02", 2.0),
    (0.92, 0.86, 0.82),
    ("rectangular_facade_tiles", 2.0),
    (0.55, 0.47, 0.42),
    (0.07, 0.14, 0.11),
)
MODERN_STYLE = Style(
    "modern",
    ("concrete_wall_008", 2.71),
    (0.55, 0.58, 0.64),
    ("plastered_wall_02", 2.0),
    (0.92, 0.92, 0.9),
    ("rectangular_facade_tiles", 2.0),
    (0.7, 0.72, 0.76),
    (0.22, 0.23, 0.25),
)
