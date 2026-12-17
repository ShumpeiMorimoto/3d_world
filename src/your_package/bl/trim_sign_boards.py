from your_package.bl.trim_pixels import RowCanvas
from your_package.bl.trim_sign_shapes import Op, paint_row

BOARD_PX = 256
BOARD_PER_ROW = 4
INNER_PX = 160
INNER_PER_ROW = 6


def _edges(kind: str, tone: str, arg: int, h: float = 0.19) -> tuple[Op, Op]:
    return (kind, 0.04, 0.05, 0.92, h, tone, arg), (kind, 0.04, 0.95 - h, 0.92, h, tone, arg)


BOARDS: tuple[tuple[Op, ...], ...] = (
    (("frame", 0.03, 0.05, 0.94, 0.9, "ink", 5),),
    _edges("hstripes", "ink", 8),
    (
        *_edges("hstripes", "mid", 8),
        ("vstripes", 0.03, 0.3, 0.14, 0.4, "mid", 8),
        ("vstripes", 0.83, 0.3, 0.14, 0.4, "mid", 8),
    ),
    _edges("checker", "ink", 12),
    _edges("dots", "ink", 8),
    _edges("zigzag", "mid", 16, 0.15),
    (
        ("frame", 0.03, 0.06, 0.94, 0.88, "mid", 4),
        ("rect", 0.08, 0.1, 0.84, 0.06, "ink", 0),
        ("rect", 0.08, 0.84, 0.84, 0.06, "ink", 0),
    ),
    (
        ("star", 0.035, 0.3, 0.13, 0.4, "ink", 0),
        ("star", 0.835, 0.3, 0.13, 0.4, "ink", 0),
        ("dots", 0.2, 0.06, 0.6, 0.15, "ink", 8),
        ("dots", 0.2, 0.79, 0.6, 0.15, "ink", 8),
    ),
)


def _bars(seed: int, rows: int, x: float, w: float) -> Op:
    return ("bars", x, 0.18, w, 0.64, "ink", seed * 100 + rows)


INNERS: tuple[tuple[Op, ...], ...] = (
    (("disc", 0.06, 0.12, 0.3, 0.76, "ink", 0), _bars(3, 3, 0.42, 0.5)),
    (("arrow_r", 0.06, 0.15, 0.42, 0.7, "ink", 0), _bars(4, 2, 0.55, 0.38)),
    (
        ("star", 0.08, 0.12, 0.27, 0.76, "ink", 0),
        ("star", 0.37, 0.12, 0.27, 0.76, "mid", 0),
        ("star", 0.66, 0.12, 0.27, 0.76, "ink", 0),
    ),
    (
        ("heart", 0.35, 0.1, 0.3, 0.8, "ink", 0),
        ("bars", 0.05, 0.3, 0.24, 0.4, "ink", 501),
        ("bars", 0.71, 0.3, 0.24, 0.4, "ink", 601),
    ),
    (("cup", 0.06, 0.1, 0.3, 0.8, "ink", 0), _bars(5, 3, 0.44, 0.48)),
    (
        ("tri_up", 0.1, 0.14, 0.24, 0.72, "ink", 0),
        ("tri_up", 0.38, 0.14, 0.24, 0.72, "mid", 0),
        ("tri_up", 0.66, 0.14, 0.24, 0.72, "ink", 0),
    ),
    (("bars", 0.08, 0.14, 0.84, 0.72, "ink", 704),),
    (
        ("fork", 0.07, 0.1, 0.26, 0.8, "ink", 0),
        ("note", 0.4, 0.1, 0.26, 0.8, "ink", 0),
        ("bars", 0.72, 0.3, 0.22, 0.4, "ink", 801),
    ),
    (("note", 0.07, 0.1, 0.28, 0.8, "ink", 0), ("vstripes", 0.45, 0.14, 0.48, 0.72, "ink", 14)),
    (("scissors", 0.06, 0.1, 0.3, 0.8, "ink", 0), _bars(9, 3, 0.44, 0.48)),
    (("ring", 0.07, 0.1, 0.3, 0.8, "ink", 8), ("diag", 0.45, 0.14, 0.48, 0.72, "ink", 16)),
    (("checker", 0.07, 0.14, 0.3, 0.72, "ink", 12), _bars(2, 3, 0.45, 0.48)),
)


def paint_board_a(rc: RowCanvas) -> None:
    paint_row(rc, BOARD_PX, BOARDS, 0)


def paint_board_b(rc: RowCanvas) -> None:
    paint_row(rc, BOARD_PX, BOARDS, BOARD_PER_ROW)


def paint_inner_a(rc: RowCanvas) -> None:
    paint_row(rc, INNER_PX, INNERS, 0)


def paint_inner_b(rc: RowCanvas) -> None:
    paint_row(rc, INNER_PX, INNERS, INNER_PER_ROW)
