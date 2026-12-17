from your_package.bl.coded.prim import Kit

WX, WY = 3.7, 2.9
WALL_H = 3.6


def slab(
    k: Kit,
    face: str,
    u: float,
    out: float,
    v0: float,
    length: float,
    thick: float,
    h: float,
    color: str,
) -> None:
    """Box on a wall: u along the wall from outside, out = centre offset from the wall plane."""
    if face == "front":
        k.box(u, -WY - out, v0, length, thick, h, color)
    elif face == "back":
        k.box(-u, WY + out, v0, length, thick, h, color)
    elif face == "left":
        k.box(-WX - out, -u, v0, thick, length, h, color)
    else:
        k.box(WX + out, u, v0, thick, length, h, color)


def window(k: Kit, face: str, u: float, v0: float, w: float, h: float) -> None:
    slab(k, face, u, 0.03, v0 - 0.08, w + 0.16, 0.06, h + 0.16, "pearl")
    slab(k, face, u, 0.05, v0, w, 0.03, h, "glass")
    slab(k, face, u, 0.07, v0, 0.05, 0.03, h, "pearl")
    slab(k, face, u, 0.07, v0 + h / 2 - 0.025, w, 0.03, 0.05, "pearl")
    slab(k, face, u, 0.09, v0 - 0.14, w + 0.3, 0.18, 0.06, "stone")


def door(k: Kit, face: str, u: float, w: float, h: float, leaf: str) -> None:
    slab(k, face, u, 0.04, 0.0, w + 0.2, 0.08, h + 0.1, "dbrown")
    slab(k, face, u, 0.07, 0.02, w, 0.05, h, leaf)
    slab(k, face, u, 0.1, 1.1, w - 0.3, 0.03, h - 1.3, "glass")
    slab(k, face, u + w / 2 - 0.14, 0.13, 0.95, 0.04, 0.08, 0.2, "steel")
    slab(k, face, u, 0.22, 0.0, w + 0.5, 0.44, 0.12, "stone")


def vent(k: Kit, face: str, u: float, v0: float) -> None:
    slab(k, face, u, 0.02, v0, 0.5, 0.04, 0.3, "steel")
    slab(k, face, u, 0.045, v0 + 0.06, 0.4, 0.02, 0.05, "win_dk")
    slab(k, face, u, 0.045, v0 + 0.18, 0.4, 0.02, 0.05, "win_dk")


def base_and_joints(k: Kit) -> None:
    k.box(0, 0, 0, 2 * WX, 2 * WY, WALL_H, "cream")
    k.box(0, 0, 0, 2 * WX + 0.08, 2 * WY + 0.08, 1.0, "stone")
    k.box(0, 0, 1.0, 2 * WX + 0.12, 2 * WY + 0.12, 0.06, "tan")
    for z in (1.6, 2.15, 2.7, 3.25):
        k.box(0, 0, z, 2 * WX + 0.03, 2 * WY + 0.03, 0.03, "tan")


def pipe(k: Kit, pts: list[tuple[float, float, float]]) -> None:
    k.tube(pts, 0.03, "steel", seg=6)


def sides(k: Kit) -> None:
    for u in (-1.5, 1.3):
        window(k, "left", u, 1.2, 1.0, 1.2)
        window(k, "right", u, 1.2, 1.0, 1.2)
    vent(k, "left", 0.0, 2.75)
    vent(k, "right", -0.1, 2.75)
    k.box(WX + 0.2, 2.0, 0.6, 0.35, 0.7, 0.45, "silver")
    k.box(WX + 0.06, 2.0, 0.9, 0.08, 0.6, 0.04, "steel")
    pipe(k, [(WX + 0.07, -2.5, 0.1), (WX + 0.07, -2.5, 3.2), (WX + 0.07, -2.2, 3.3)])


def back(k: Kit) -> None:
    window(k, "back", -1.9, 1.2, 1.0, 1.1)
    window(k, "back", 0.2, 1.2, 1.0, 1.1)
    door(k, "back", 2.4, 0.9, 2.0, "teal")
    vent(k, "back", -1.0, 2.7)
    vent(k, "back", 1.2, 2.7)
    pipe(k, [(-3.1, WY + 0.07, 0.1), (-3.1, WY + 0.07, 2.2), (-2.5, WY + 0.07, 2.2)])
    k.box(-3.3, WY + 0.12, 0.7, 0.45, 0.2, 0.55, "silver")
