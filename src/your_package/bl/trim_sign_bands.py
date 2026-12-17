from your_package.bl.trim_pixels import RowCanvas
from your_package.bl.trim_sign_shapes import Op, paint_row

CELL_PX = 128
PER_ROW = 8


def _bars(seed: int, rows: int, x: float = 0.08, w: float = 0.84) -> Op:
    return ("bars", x, 0.2, w, 0.6, "ink", seed * 100 + rows)


DESIGNS: tuple[tuple[Op, ...], ...] = (
    (_bars(3, 2),),
    (("disc", 0.07, 0.14, 0.29, 0.72, "ink", 0), _bars(4, 3, 0.45, 0.48)),
    (("vstripes", 0.06, 0.12, 0.88, 0.76, "mid", 12), ("rect", 0.06, 0.4, 0.88, 0.2, "ink", 0)),
    (("arrow_r", 0.08, 0.18, 0.5, 0.64, "ink", 0), _bars(5, 2, 0.64, 0.3)),
    (
        ("star", 0.07, 0.14, 0.27, 0.72, "ink", 0),
        ("star", 0.37, 0.14, 0.27, 0.72, "mid", 0),
        ("star", 0.67, 0.14, 0.27, 0.72, "ink", 0),
    ),
    (("heart", 0.07, 0.16, 0.3, 0.68, "ink", 0), _bars(6, 3, 0.45, 0.48)),
    (
        ("tri_up", 0.07, 0.16, 0.2, 0.68, "ink", 0),
        ("tri_up", 0.3, 0.16, 0.2, 0.68, "mid", 0),
        ("tri_up", 0.53, 0.16, 0.2, 0.68, "ink", 0),
        ("tri_up", 0.76, 0.16, 0.17, 0.68, "mid", 0),
    ),
    (("diag", 0.06, 0.14, 0.88, 0.72, "ink", 22),),
    (("cup", 0.07, 0.12, 0.3, 0.76, "ink", 0), _bars(7, 3, 0.46, 0.46)),
    (("fork", 0.07, 0.12, 0.26, 0.76, "ink", 0), _bars(8, 2, 0.42, 0.5)),
    (
        ("note", 0.08, 0.12, 0.3, 0.76, "ink", 0),
        ("note", 0.4, 0.12, 0.3, 0.76, "mid", 0),
        _bars(9, 2, 0.74, 0.2),
    ),
    (("scissors", 0.07, 0.12, 0.3, 0.76, "ink", 0), _bars(1, 3, 0.46, 0.46)),
    (("checker", 0.06, 0.15, 0.88, 0.7, "ink", 9),),
    (
        ("ring", 0.08, 0.14, 0.26, 0.72, "ink", 5),
        ("ring", 0.38, 0.14, 0.26, 0.72, "mid", 5),
        ("ring", 0.68, 0.14, 0.26, 0.72, "ink", 5),
    ),
    (("dots", 0.06, 0.14, 0.88, 0.72, "ink", 7),),
    (
        ("diamond", 0.07, 0.14, 0.2, 0.72, "ink", 0),
        ("diamond", 0.28, 0.14, 0.2, 0.72, "mid", 0),
        ("diamond", 0.49, 0.14, 0.2, 0.72, "ink", 0),
        ("diamond", 0.7, 0.14, 0.2, 0.72, "mid", 0),
    ),
)


def paint_band_a(rc: RowCanvas) -> None:
    paint_row(rc, CELL_PX, DESIGNS, 0)


def paint_band_b(rc: RowCanvas) -> None:
    paint_row(rc, CELL_PX, DESIGNS, PER_ROW)
