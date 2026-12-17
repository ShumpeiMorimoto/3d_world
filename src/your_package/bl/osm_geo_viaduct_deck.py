from math import hypot

from your_package.bl.osm_geo_buf import MeshBuf
from your_package.bl.osm_geo_viaduct_foot import foot, low_foot
from your_package.bl.osm_geo_viaduct_portal import build_portal
from your_package.bl.osm_geo_viaduct_ribbon import band, edge, normals, prism, slab
from your_package.bl.osm_geo_viaduct_track import build_tracks
from your_package.bl.osm_ground import FLAT, Ground
from your_package.bl.osm_plan_types import Point, Viaduct

PIER_EVERY = {"metro": 2, "motorway": 3, "footbridge": 3}
THICK = {"metro": 1.2, "motorway": 1.4, "footbridge": 0.6}
COLUMN_W = {"metro": 1.3, "motorway": 2.0, "footbridge": 0.8}
CAP_H = 1.0
LINE_W = 0.15
LINE_Z = 0.03
POST_STEP_M = 3.0
MIN_COLUMN_M = 0.3


def _deck_z(v: Viaduct) -> list[float]:
    return list(v.zs) if v.zs else [v.z] * len(v.points)


def _tangent(pts: tuple[Point, ...], i: int) -> Point:
    a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
    d = hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def _piers(v: Viaduct, buf: MeshBuf, ground: Ground) -> None:
    every = PIER_EVERY[v.kind]
    last = len(v.points) - 1
    hs = v.halves or (v.width / 2,) * len(v.points)
    zd = _deck_z(v)
    for i, p in enumerate(v.points):
        end = (i == 0 and v.caps[0]) or (i == last and v.caps[1])
        if not (end or (0 < i < last and i % every == 0)):
            continue
        t = _tangent(v.points, i)
        z_cap = zd[i] - THICK[v.kind]
        cap_h = CAP_H if v.kind != "footbridge" else 0.4
        z_ground = float(foot(ground, p))
        if z_cap - cap_h - z_ground < MIN_COLUMN_M:
            continue
        prism(
            buf, p[0], p[1], t, 1.6, hs[i] * 2 - 1.0, z_cap - cap_h, z_cap, "ruin_gray", "ruin_gray"
        )
        w = COLUMN_W[v.kind]
        prism(buf, p[0], p[1], t, w, w, z_ground, z_cap - cap_h, "ruin_gray", "ruin_gray")


def _lines(v: Viaduct, buf: MeshBuf, nrm: list[Point]) -> None:
    hs = v.halves or (v.width / 2,) * len(v.points)
    zd = _deck_z(v)
    z = [x + LINE_Z for x in zd]
    for off in (-1.0, 1.0):
        pts = [h - 0.6 for h in hs]
        band(
            buf,
            edge(v.points, nrm, [off * x + LINE_W / 2 for x in pts]),
            edge(v.points, nrm, [off * x - LINE_W / 2 for x in pts]),
            z,
            "white",
        )
    for a, b, na, nb, za, zb in zip(v.points, v.points[1:], nrm, nrm[1:], zd, zd[1:], strict=False):
        for f0, f1 in ((0.1, 0.4), (0.6, 0.9)):
            p0 = (a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0)
            p1 = (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)
            nx = (na[0] + nb[0]) / 2 * LINE_W / 2
            ny = (na[1] + nb[1]) / 2 * LINE_W / 2
            band(
                buf,
                [(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny)],
                [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny)],
                [za + (zb - za) * f0 + LINE_Z, za + (zb - za) * f1 + LINE_Z],
                "white",
            )


def _railing(v: Viaduct, buf: MeshBuf, left: list[Point], right: list[Point]) -> None:
    for e_out, sign in ((left, 1.0), (right, -1.0)):
        nrm = normals(e_out)
        inner = edge(e_out, nrm, -sign * 0.08)
        lo, hi = (e_out, inner) if sign > 0 else (inner, e_out)
        slab(buf, lo, hi, v.z, v.z + 0.5, "steel", "steel")
        slab(buf, lo, hi, v.z + 1.0, v.z + 1.12, "silver", "steel")
        for a, b in zip(e_out, e_out[1:], strict=False):
            length = hypot(b[0] - a[0], b[1] - a[1])
            t = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
            for k in range(int(length // POST_STEP_M) + 1):
                u = min(k * POST_STEP_M, length)
                prism(
                    buf,
                    a[0] + t[0] * u,
                    a[1] + t[1] * u,
                    t,
                    0.1,
                    0.1,
                    v.z,
                    v.z + 1.0,
                    "steel",
                    "steel",
                )


def _parapets(v: Viaduct, buf: MeshBuf, left: list[Point], right: list[Point], h: float) -> None:
    zd = _deck_z(v)
    for e_out, sign in ((left, 1.0), (right, -1.0)):
        nrm = normals(e_out)
        inner = edge(e_out, nrm, -sign * 0.35)
        lo, hi = (e_out, inner) if sign > 0 else (inner, e_out)
        slab(buf, lo, hi, zd, [x + h for x in zd], "silver", "ruin_gray")


def build_deck(v: Viaduct, buf: MeshBuf, ground: Ground = FLAT) -> None:
    nrm = normals(v.points)
    hs = list(v.halves or (v.width / 2,) * len(v.points))
    left = edge(v.points, nrm, hs)
    right = edge(v.points, nrm, [-h for h in hs])
    top = {"metro": "gray", "motorway": "asphalt", "footbridge": "pave_mid"}[v.kind]
    zd = _deck_z(v)
    retain = v.mode == "retain"
    z0 = (
        [low_foot(ground, a, b, c) for a, b, c in zip(left, right, v.points, strict=True)]
        if retain
        else [z - THICK[v.kind] for z in zd]
    )
    caps = (v.caps[0] and not v.portal[0], v.caps[1] and not v.portal[1])
    slab(buf, left, right, z0, zd, top, "silver", bottom=None if retain else "steel", caps=caps)
    if not retain:
        _piers(v, buf, ground)
    for end in (0, 1):
        if v.portal[end]:
            build_portal(v, buf, ground, end)
    if v.kind == "metro":
        _parapets(v, buf, left, right, 0.8)
        build_tracks(v, buf)
    elif v.kind == "motorway":
        _parapets(v, buf, left, right, 1.0)
        _lines(v, buf, nrm)
    else:
        _railing(v, buf, left, right)
