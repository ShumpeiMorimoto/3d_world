from your_package.bl.coded.prim import Kit

JOINT = 0.07
PROUD = 0.04


def joints(
    k: Kit,
    w: float,
    d: float,
    z0: float,
    h: float,
    rows: int,
    step: float,
    color: str,
    faces: str = "fbls",
    x: float = 0.0,
    y: float = 0.0,
) -> None:
    """Staggered vertical mortar joints on the chosen faces (f/b = -Y/+Y, l/s = -X/+X)."""
    rh = h / rows
    for f in faces:
        along_x = f in "fb"
        span = w if along_x else d
        plane = (d if along_x else w) / 2 + PROUD / 2 - 0.01
        sign = -1.0 if f in "fl" else 1.0
        for r in range(rows):
            off = 0.0 if r % 2 == 0 else step / 2
            p = -span / 2 + step / 2 + off
            while p < span / 2 - 0.3:
                u, v = (p, sign * plane) if along_x else (sign * plane, p)
                cw, cd = (JOINT, PROUD) if along_x else (PROUD, JOINT)
                k.box(x + u, y + v, z0 + r * rh, cw, cd, rh, color)
                p += step


def quoins(
    k: Kit, w: float, d: float, z0: float, h: float, rows: int, size: float, color: str
) -> None:
    rh = h / rows
    for r in range(rows):
        for ix, sx in enumerate((-1, 1)):
            for iy, sy in enumerate((-1, 1)):
                if (r + ix + iy) % 2:
                    continue
                k.box(sx * (w / 2 - size / 2 + 0.02), sy * (d / 2 - size / 2 + 0.02), z0 + r * rh,
                      size, size, rh * 0.94, color)  # fmt: skip
