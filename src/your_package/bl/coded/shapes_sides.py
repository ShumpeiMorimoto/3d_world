from your_package.bl.coded.prim import Kit

SIDE_DIR = {"front": (0, -1), "back": (0, 1), "left": (-1, 0), "right": (1, 0)}


def openings(
    k: Kit,
    side: str,
    plane: float,
    centres: list[float],
    z: float,
    w: float,
    h: float,
    frame: str,
    pane: str,
) -> None:
    """Window or door frames with a pane on one side's wall plane; centres run along the wall."""
    sx, sy = SIDE_DIR[side]
    dw, dd = (0.08, w) if sx else (w, 0.08)
    fw, fd = (0.06, w + 0.14) if sx else (w + 0.14, 0.06)
    for c in centres:
        x, y = (plane, c) if sx else (c, plane)
        low = min(0.07, z)
        k.box(x + sx * 0.03, y + sy * 0.03, z - low, fw, fd, h + 0.07 + low, frame)
        k.box(x + sx * 0.06, y + sy * 0.06, z, dw, dd, h, pane)


def band(k: Kit, side: str, plane: float, length: float, z: float, h: float, color: str) -> None:
    sx, sy = SIDE_DIR[side]
    x, y = (plane + sx * 0.05, 0.0) if sx else (0.0, plane + sy * 0.05)
    k.box(x, y, z, 0.12 if sx else length, length if sx else 0.12, h, color)
