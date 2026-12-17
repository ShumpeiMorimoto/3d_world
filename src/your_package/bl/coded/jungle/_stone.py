import math

from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points

STONE, DARK, MSTONE = "ruin_warm", "ruin_dk", "moss_stone"
MOSS = ("moss", "vine", "vine")
FACE = {"f": (0, -1), "b": (0, 1), "l": (-1, 0), "s": (1, 0)}


GAP = 0.1


def tiles(
    k: Kit, w: float, d: float, z0: float, h: float, rows: int, step: float,
    color: str, faces: str, x: float, y: float,
) -> None:  # fmt: skip
    alt = STONE if color == MSTONE else MSTONE
    rh = h / rows
    for f in faces:
        along_x = f in "fb"
        span = w if along_x else d
        plane = (d if along_x else w) / 2 + 0.025
        sign = -1.0 if f in "fl" else 1.0
        for r in range(rows):
            edges = [-span / 2]
            p = -span / 2 + (step * 0.55 if r % 2 else step)
            while p < span / 2 - 0.4:
                edges.append(p)
                p += step * (0.8 + 0.4 * ((r * 5 + len(edges)) % 3) / 2)
            edges.append(span / 2)
            for i, (a, b) in enumerate(zip(edges, edges[1:], strict=False)):
                pick = (r * 7 + i * 3 + len(f)) % 8
                if pick == 5:
                    continue
                tint = DARK if pick == 2 else alt if pick in (1, 4, 6) else color
                u, v = ((a + b) / 2, sign * plane) if along_x else (sign * plane, (a + b) / 2)
                ln = b - a - GAP
                cw, cd = (ln, 0.05) if along_x else (0.05, ln)
                k.box(x + u, y + v, z0 + r * rh + GAP / 2, cw, cd, rh - GAP, tint)


def block(
    k: Kit, w: float, d: float, z0: float, h: float, rows: int, step: float,
    faces: str = "fbls", x: float = 0.0, y: float = 0.0, color: str = STONE,
) -> None:  # fmt: skip
    k.box(x, y, z0, w, d, h - 0.06, DARK)
    k.box(x, y, z0 + h - 0.08, w + 0.04, d + 0.04, 0.08, color)
    tiles(k, w, d, z0, h - 0.08, rows, step, color, faces, x, y)


def moss_cap(
    k: Kit, seed: int, w: float, d: float, h: float, at: tuple[float, float, float],
    drips: int = 2,
) -> None:  # fmt: skip
    x, y, z = at
    k.hull(rock_points(seed, (w, d, h * 2.1), 11, rough=0.3), *MOSS, at=(x, y, z - h * 1.1))
    for i, (sx, sy) in enumerate(((0.3, 0.28), (-0.3, 0.26), (0.05, -0.3))[:drips]):
        sw, sd = 0.45 * w, 0.3 * d
        k.hull(
            rock_points(seed + 7 * i + 1, (sw, sd, h * 1.6), 7, rough=0.3), *MOSS,
            at=(x + sx * w, y + sy * d, z - h * 0.9),
        )  # fmt: skip


def moss_drape(
    k: Kit, face: str, plane: float, along: float, z_top: float, w: float, drop: float, seed: int,
    thick: float = 0.3,
) -> None:  # fmt: skip
    sx, sy = FACE[face]
    rz = 0.0 if sy else math.pi / 2
    out = thick / 2 - 0.18
    pts = rock_points(seed, (w, thick, drop), 12, rough=0.3)
    x, y = (plane + sx * out, along) if sx else (along, plane + sy * out)
    k.hull(pts, *MOSS, at=(x, y, z_top - drop), rz=rz)


def face_box(
    k: Kit, face: str, plane: float, along: float, z0: float, w: float, h: float,
    color: str, proud: float = 0.1,
) -> None:  # fmt: skip
    sx, sy = FACE[face]
    if sx:
        k.box(plane + sx * proud / 2, along, z0, proud, w, h, color)
    else:
        k.box(along, plane + sy * proud / 2, z0, w, proud, h, color)


def frieze(
    k: Kit, face: str, plane: float, length: float, z0: float, h: float,
    cell: float = 0.5, color: str = DARK, centre: float = 0.0,
) -> None:  # fmt: skip
    n = int(length / cell)
    for i in range(0, n, 2):
        face_box(k, face, plane, centre - length / 2 + cell * (i + 0.5), z0, cell, h, color, 0.08)


def mask(k: Kit, face: str, plane: float, along: float, z0: float, s: float = 1.0) -> None:
    face_box(k, face, plane, along, z0, s, s, DARK, 0.1)
    for dx in (-0.25, 0.25):
        face_box(k, face, plane, along + dx * s, z0 + 0.58 * s, 0.2 * s, 0.2 * s, "ochre", 0.16)
    face_box(k, face, plane, along, z0 + 0.14 * s, 0.5 * s, 0.18 * s, "ochre", 0.16)


def column(
    k: Kit, x: float, y: float, z0: float, h: float, r: float, color: str = STONE, seg: int = 8
) -> None:
    k.cyl(x, y, z0, r * 1.25, 0.25, DARK, seg=seg)
    n = 3
    dh = (h - 0.55) / n
    for i in range(n):
        k.cyl(x, y, z0 + 0.25 + i * dh, r, dh, color if i % 2 == 0 else MSTONE, seg=seg)
    k.box(x, y, z0 + h - 0.3, r * 2.7, r * 2.7, 0.3, DARK)


ROCKT = ("moss", "ruin_warm", "ruin_dk")


def vines(
    k: Kit, face: str, plane: float, alongs: list[float], z_top: float, length: float
) -> None:
    for i, a in enumerate(alongs):
        ln = length * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        face_box(k, face, plane, a, z_top - ln, 0.14, ln, "vine", 0.1)
        moss_drape(k, face, plane, a + 0.05, z_top - ln * 0.35, 0.55, 0.9, 90 + i)
