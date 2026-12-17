from your_package.bl.trim_pixels import RowCanvas
from your_package.bl.trim_sign_shapes import Op, paint_row

CELL_PX = 64


def _column(
    kind: str, tones: tuple[str, ...], y0: float, step: float, h: float, arg: int = 0
) -> tuple[Op, ...]:
    return tuple((kind, 0.12, y0 + step * i, 0.76, h, t, arg) for i, t in enumerate(tones))


INK_MID = ("ink", "mid", "ink", "mid")
DESIGNS: tuple[tuple[Op, ...], ...] = (
    (("bars", 0.1, 0.06, 0.8, 0.88, "ink", 112),),
    (
        ("disc", 0.12, 0.04, 0.76, 0.19, "ink", 0),
        ("bars", 0.1, 0.3, 0.8, 0.4, "ink", 506),
        ("disc", 0.12, 0.77, 0.76, 0.19, "mid", 0),
    ),
    (
        *_column("star", ("ink", "mid", "ink"), 0.04, 0.22, 0.2),
        ("bars", 0.1, 0.72, 0.8, 0.22, "ink", 403),
    ),
    (("arrow_d", 0.12, 0.05, 0.76, 0.3, "ink", 0), ("bars", 0.1, 0.42, 0.8, 0.5, "ink", 705)),
    _column("heart", ("ink", "mid", "ink"), 0.05, 0.31, 0.26),
    _column("tri_up", INK_MID, 0.05, 0.235, 0.2),
    (
        ("cup", 0.08, 0.04, 0.84, 0.2, "ink", 0),
        ("bars", 0.1, 0.32, 0.8, 0.36, "ink", 405),
        ("fork", 0.08, 0.76, 0.84, 0.2, "ink", 0),
    ),
    (("hstripes", 0.1, 0.05, 0.8, 0.9, "ink", 16),),
    (
        ("note", 0.1, 0.04, 0.8, 0.2, "ink", 0),
        ("ring", 0.12, 0.3, 0.76, 0.19, "mid", 6),
        ("bars", 0.1, 0.56, 0.8, 0.38, "ink", 606),
    ),
    (("checker", 0.12, 0.05, 0.76, 0.9, "ink", 112),),
    (
        ("scissors", 0.08, 0.04, 0.84, 0.22, "ink", 0),
        ("bars", 0.1, 0.34, 0.8, 0.32, "ink", 205),
        ("star", 0.12, 0.74, 0.76, 0.2, "mid", 0),
    ),
    (
        ("ring", 0.12, 0.05, 0.76, 0.19, "ink", 6),
        ("ring", 0.12, 0.38, 0.76, 0.19, "mid", 6),
        ("ring", 0.12, 0.71, 0.76, 0.19, "ink", 6),
    ),
    _column("diamond", INK_MID, 0.05, 0.235, 0.2),
    (("dots", 0.1, 0.06, 0.8, 0.88, "ink", 7),),
    (("frame", 0.1, 0.04, 0.8, 0.92, "ink", 4), ("bars", 0.22, 0.12, 0.56, 0.76, "mid", 308)),
    _column("zigzag", INK_MID, 0.05, 0.235, 0.15, 16),
)


def paint_tall(rc: RowCanvas) -> None:
    paint_row(rc, CELL_PX, DESIGNS, 0)
