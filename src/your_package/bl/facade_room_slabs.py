Range = tuple[float, float]
Box = tuple[Range, Range, Range]

WALL_T = 0.05
PARTS = ("floor", "ceiling", "back", "left", "right")


def slab_boxes(u: Range, n_front: float, depth: float, v: Range) -> dict[str, Box]:
    n_back = n_front - depth
    return {
        "floor": (u, (n_back, n_front), (v[0] - WALL_T, v[0])),
        "ceiling": (u, (n_back, n_front), (v[1], v[1] + WALL_T)),
        "back": (u, (n_back - WALL_T, n_back), (v[0] - WALL_T, v[1] + WALL_T)),
        "left": ((u[0], u[0] + WALL_T), (n_back, n_front), v),
        "right": ((u[1] - WALL_T, u[1]), (n_back, n_front), v),
    }
