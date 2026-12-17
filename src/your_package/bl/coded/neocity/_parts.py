from your_package.bl.coded.prim import Kit
from your_package.bl.coded.shapes_sides import SIDE_DIR, band, openings

SIDE_SET = ("front", "back", "left", "right")


def piers(
    k: Kit, side: str, plane: float, length: float, z: float, h: float, pitch: float, color: str
) -> None:
    n = max(1, round(length / pitch))
    sx, sy = SIDE_DIR[side]
    for i in range(n + 1):
        c = -length / 2 + length * i / n
        if sx:
            k.box(plane + sx * 0.1, c, z, 0.1, 0.14, h, color)
        else:
            k.box(c, plane + sy * 0.1, z, 0.14, 0.1, h, color)


def ribbons(
    k: Kit,
    w: float,
    d: float,
    z: float,
    h: float,
    color: str,
    inset: float = 1.0,
    pitch: float = 0.0,
    pier: str = "silver",
) -> None:
    for side in SIDE_SET:
        along = w if side in ("front", "back") else d
        plane = {"front": -d / 2, "back": d / 2, "left": -w / 2, "right": w / 2}[side]
        band(k, side, plane, along - 2 * inset, z, h, color)
        if pitch:
            piers(k, side, plane, along - 2 * inset, z, h, pitch, pier)


def base_bays(
    k: Kit,
    x: float,
    y: float,
    w: float,
    d: float,
    base_h: float,
    door: float,
    pane: str,
    doors: tuple[float, ...] = (),
) -> None:
    top = base_h - 0.5
    for side, plane, along, c0 in (
        ("front", y - d / 2, w, x),
        ("left", x - w / 2, d, y),
        ("right", x + w / 2, d, y),
    ):
        n = max(2, round((along - 2.0) / 2.4))
        pitch = (along - 2.0) / n
        sx, sy = SIDE_DIR[side]
        for i in range(n):
            c = -along / 2 + 1.0 + pitch * (i + 0.5)
            if side == "front" and (abs(c) < door or any(abs(c - o) < 1.6 for o in doors)):
                continue
            px, py = (plane + sx * 0.14, c0 + c) if sx else (c0 + c, plane + sy * 0.14)
            k.box(
                px,
                py,
                0.8,
                0.08 if sx else pitch - 0.3,
                pitch - 0.3 if sx else 0.08,
                top - 0.8,
                "glass_dk",
            )
        for i in range(n + 1):
            c = -along / 2 + 1.0 + pitch * i
            px, py = (plane + sx * 0.18, c0 + c) if sx else (c0 + c, plane + sy * 0.18)
            k.box(px, py, 0.0, 0.1 if sx else 0.16, 0.16 if sx else 0.1, top + 0.1, "graphite")


def facade_block(
    k: Kit,
    x: float,
    y: float,
    z0: float,
    w: float,
    d: float,
    h: float,
    wall: str,
    glass: str,
    rib: str,
    step: float = 3.6,
    base_h: float = 0.0,
    base: str = "steel",
    fins: int = 0,
    pane: str = "",
    bays: bool = True,
    glass2: str = "",
) -> None:
    k.box(x, y, z0, w, d, h, wall, bevel=0.05)
    g0 = z0 + base_h + 0.5
    gh = h - base_h - 1.1
    lo = gh / 2 if glass2 else gh
    for gz, gl, gc in ((g0, lo, glass), (g0 + lo, gh - lo, glass2)):
        if gl <= 0:
            continue
        k.box(x, y - d / 2 - 0.02, gz, w - 1.2, 0.1, gl, gc)
        k.box(x, y + d / 2 + 0.02, gz, w - 1.2, 0.1, gl, gc)
        k.box(x - w / 2 - 0.02, y, gz, 0.1, d - 1.2, gl, gc)
        k.box(x + w / 2 + 0.02, y, gz, 0.1, d - 1.2, gl, gc)
    if base_h:
        k.box(x, y, z0, w + 0.2, d + 0.2, base_h, base, bevel=0.05)
        if bays and z0 == 0.0:
            base_bays(k, x, y, w, d, base_h, 2.4, pane or glass)
    for i in range(1, int((h - base_h) // step) + 1):
        k.box(x, y, z0 + base_h + step * i - 0.15, w + 0.24, d + 0.24, 0.3, rib)
    for i in range(fins):
        off = (i + 1) / (fins + 1) - 0.5
        k.box(x + off * (w - 1.2), y - d / 2 - 0.09, g0, 0.14, 0.08, gh, rib)
        k.box(x + off * (w - 1.2), y + d / 2 + 0.09, g0, 0.14, 0.08, gh, rib)
        k.box(x - w / 2 - 0.09, y + off * (d - 1.2), g0, 0.08, 0.14, gh, rib)
        k.box(x + w / 2 + 0.09, y + off * (d - 1.2), g0, 0.08, 0.14, gh, rib)


def lobby_door(k: Kit, plane: float, x: float, frame: str, pane: str, w: float = 2.6) -> None:
    openings(k, "front", plane, [x], 0.0, w, 2.4, frame, pane)
