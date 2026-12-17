from collections.abc import Callable
from math import cos, hypot, pi, sin

from your_package.bl.osm_geo_buf import MeshBuf, Vec3
from your_package.bl.osm_geo_viaduct_foot import foot, high_ground, low_foot
from your_package.bl.osm_geo_viaduct_portal import build_portal
from your_package.bl.osm_geo_viaduct_ribbon import band, edge, face, normals, prism, slab
from your_package.bl.osm_geo_viaduct_track import build_tracks
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_types import Point, Viaduct

PIER_W = 1.1
SPRING_H = 2.4
MAX_RISE = 3.2
ARCH_N = 6
RECESS_D = 0.6
CORNICE_H = 0.4
CORNICE_OUT = 0.15
PARAPET_H = 0.9
PARAPET_T = 0.35
GIRDER_DEPTH = 2.3
RIB_STEP_M = 3.0
WALL_COLOR = "stone"
DEEP_COLOR = "char"
REVEAL_COLOR = "ruin_dk"
TRIM_COLOR = "ruin_gray"
CROWN_GAP_M = 1.4


def _halves(v: Viaduct) -> tuple[list[Point], list[Point], list[Point]]:
    nrm = normals(v.points)
    hs = v.halves or (v.width / 2,) * len(v.points)
    return edge(v.points, nrm, list(hs)), edge(v.points, nrm, [-h for h in hs]), nrm


def _bay(buf: MeshBuf, a: Point, b: Point, out: Point, ztop: float, zb: float, ab: float) -> None:
    length = hypot(b[0] - a[0], b[1] - a[1])
    e = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
    ov = (out[0], out[1], 0.0)

    def p(u: float, z: float, depth: float = 0.0):
        return (a[0] + e[0] * u - out[0] * depth, a[1] + e[1] * u - out[1] * depth, z)

    aw = length - 2 * PIER_W
    room = ztop - ab - CROWN_GAP_M
    spring = min(SPRING_H, room / 2)
    free = room - spring
    rise = min(aw / 2, MAX_RISE if free >= MAX_RISE - 1e-9 else free)
    curve = [
        (PIER_W + aw / 2 * (1 - cos(pi * i / ARCH_N)), ab + spring + rise * sin(pi * i / ARCH_N))
        for i in range(ARCH_N + 1)
    ]
    face(buf, [p(0, zb), p(PIER_W, zb), p(PIER_W, ztop), p(0, ztop)], ov, WALL_COLOR)
    face(
        buf,
        [p(length - PIER_W, zb), p(length, zb), p(length, ztop), p(length - PIER_W, ztop)],
        ov,
        WALL_COLOR,
    )
    for (u0, z0), (u1, z1) in zip(curve, curve[1:], strict=False):
        face(buf, [p(u0, z0), p(u1, z1), p(u1, ztop), p(u0, ztop)], ov, WALL_COLOR)
    back = [p(PIER_W, zb, RECESS_D), p(length - PIER_W, zb, RECESS_D)]
    back += [p(u, z, RECESS_D) for u, z in reversed(curve)]
    face(buf, back, ov, DEEP_COLOR)
    for u, sx in ((PIER_W, 1.0), (length - PIER_W, -1.0)):
        face(
            buf,
            [p(u, zb), p(u, ab + spring), p(u, ab + spring, RECESS_D), p(u, zb, RECESS_D)],
            (e[0] * sx, e[1] * sx, 0.0),
            REVEAL_COLOR,
        )
    cu, cz = PIER_W + aw / 2, ab + spring
    for (u0, z0), (u1, z1) in zip(curve, curve[1:], strict=False):
        mu, mz = (u0 + u1) / 2, (z0 + z1) / 2
        hint = (e[0] * (cu - mu), e[1] * (cu - mu), cz - mz)
        face(
            buf,
            [p(u0, z0), p(u1, z1), p(u1, z1, RECESS_D), p(u0, z0, RECESS_D)],
            hint,
            REVEAL_COLOR,
        )
    _cornice(buf, p, length, ztop, ov)


def _cornice(buf: MeshBuf, p, length: float, ztop: float, ov: Vec3) -> None:
    zc = ztop - CORNICE_H
    face(
        buf,
        [
            p(0, zc, -CORNICE_OUT),
            p(length, zc, -CORNICE_OUT),
            p(length, ztop, -CORNICE_OUT),
            p(0, ztop, -CORNICE_OUT),
        ],
        ov,
        TRIM_COLOR,
    )
    face(
        buf,
        [p(0, ztop, -CORNICE_OUT), p(length, ztop, -CORNICE_OUT), p(length, ztop), p(0, ztop)],
        (0.0, 0.0, 1.0),
        TRIM_COLOR,
    )
    face(
        buf,
        [p(0, zc, -CORNICE_OUT), p(length, zc, -CORNICE_OUT), p(length, zc), p(0, zc)],
        (0.0, 0.0, -1.0),
        TRIM_COLOR,
    )


def _parapets(
    buf: MeshBuf, v: Viaduct, left: list[Point], right: list[Point], nrm: list[Point]
) -> None:
    for e_out in (left, right):
        sign = 1.0 if e_out is left else -1.0
        inner = [
            (p[0] - n[0] * sign * PARAPET_T, p[1] - n[1] * sign * PARAPET_T)
            for p, n in zip(e_out, nrm, strict=True)
        ]
        lo, hi = (e_out, inner) if sign > 0 else (inner, e_out)
        slab(buf, lo, hi, v.z, v.z + PARAPET_H, "silver", TRIM_COLOR)


def _plain(buf: MeshBuf, a: Point, b: Point, out: Point, ztop: float, zb: float) -> None:
    length = hypot(b[0] - a[0], b[1] - a[1])
    e = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
    ov = (out[0], out[1], 0.0)

    def p(u: float, z: float, depth: float = 0.0):
        return (a[0] + e[0] * u - out[0] * depth, a[1] + e[1] * u - out[1] * depth, z)

    face(buf, [p(0, zb), p(length, zb), p(length, ztop), p(0, ztop)], ov, WALL_COLOR)
    _cornice(buf, p, length, ztop, ov)


def build_wall(v: Viaduct, buf: MeshBuf, ground: Ground = FLAT) -> None:
    left, right, nrm = _halves(v)
    band(buf, left, right, v.z, "gray")
    for e_out, sign in ((left, 1.0), (right, -1.0)):
        for i in range(len(e_out) - 1):
            a, b = e_out[i], e_out[i + 1]
            d = hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            out = (-(b[1] - a[1]) / d * sign, (b[0] - a[0]) / d * sign)
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            zb = low_foot(ground, a, mid, b)
            if v.mode == "retain":
                _plain(buf, a, b, out, v.z, zb)
            else:
                _bay(buf, a, b, out, v.z, zb, high_ground(ground, a, mid, b))
    caps = (v.caps[0] and not v.portal[0], v.caps[1] and not v.portal[1])
    _caps(buf, v, left, right, lambda q: float(foot(ground, q)), WALL_COLOR, caps)
    for end in (0, 1):
        if v.portal[end]:
            build_portal(v, buf, ground, end)
    _parapets(buf, v, left, right, nrm)
    build_tracks(v, buf)


def _caps(
    buf: MeshBuf,
    v: Viaduct,
    left: list[Point],
    right: list[Point],
    base: Callable[[Point], float],
    color: str,
    caps: tuple[bool, bool],
) -> None:
    for use, i, j in ((caps[0], 0, 1), (caps[1], -1, -2)):
        if use:
            a, b = left[i], right[i]
            out = (
                a[0] + b[0] - left[j][0] - right[j][0],
                a[1] + b[1] - left[j][1] - right[j][1],
                0.0,
            )
            face(buf, [(*a, base(a)), (*b, base(b)), (*b, v.z), (*a, v.z)], out, color)


def build_girder(v: Viaduct, buf: MeshBuf, ground: Ground = FLAT) -> None:
    left, right, nrm = _halves(v)
    zb = v.z - GIRDER_DEPTH
    slab(buf, left, right, zb, v.z, "gray", "pine", bottom="char")
    _caps(buf, v, left, right, lambda _q: zb, "pine", v.caps)
    for e_out, sign in ((left, 1.0), (right, -1.0)):
        for a, b in zip(e_out, e_out[1:], strict=False):
            length = hypot(b[0] - a[0], b[1] - a[1])
            t = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
            n = (-t[1] * sign, t[0] * sign)
            for k in range(int(length // RIB_STEP_M)):
                u = RIB_STEP_M * (k + 0.5) + (length % RIB_STEP_M) / 2
                prism(
                    buf,
                    a[0] + t[0] * u + n[0] * 0.08,
                    a[1] + t[1] * u + n[1] * 0.08,
                    t,
                    0.3,
                    0.16,
                    zb + 0.25,
                    v.z - 0.25,
                    "pine",
                    "pine",
                )
    _parapets(buf, v, left, right, nrm)
    build_tracks(v, buf)
