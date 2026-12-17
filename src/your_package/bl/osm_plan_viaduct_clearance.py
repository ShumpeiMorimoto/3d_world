from dataclasses import dataclass, replace
from math import ceil

from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import Viaduct
from your_package.bl.osm_plan_viaduct_bundle import Bundle, piece

OPEN_MIN_M = 2.5
SAMPLE_M = 1.0
MIN_OPEN_M = 8.0
MIN_KEEP_M = 6.0
LATERAL = (-1.0, 0.0, 1.0)


@dataclass(frozen=True, slots=True)
class Run:
    mode: str
    lo: float
    hi: float


def underside_gap(b: Bundle, s: float, z: float, thick: float, ground: Ground) -> float:
    c, h = b.centre_half(s)
    g = max(ground(*b.world(s, c + f * h)) for f in LATERAL)
    return z - thick - g


def clearance_runs(
    b: Bundle, lo: float, hi: float, z: float, thick: float, ground: Ground
) -> list[Run]:
    """Open (piers), retain (solid wall to the ground) and closed (underside below ground) runs."""
    if ground.flat:
        return [Run("open", lo, hi)]
    n = max(1, ceil((hi - lo) / SAMPLE_M))
    ss = [lo + (hi - lo) * k / n for k in range(n + 1)]
    modes = []
    for s in ss:
        gap = underside_gap(b, s, z, thick, ground)
        modes.append("closed" if gap < 0 else "retain" if gap < OPEN_MIN_M else "open")
    spans: list[list] = []
    for k, m in enumerate(modes):
        if spans and spans[-1][0] == m:
            spans[-1][2] = k
        else:
            spans.append([m, k, k])
    for sp in spans:
        if sp[0] == "open" and (ss[sp[2]] - ss[sp[1]]) < MIN_OPEN_M and len(spans) > 1:
            sp[0] = "retain"
    merged: list[list] = []
    for sp in spans:
        if merged and merged[-1][0] == sp[0]:
            merged[-1][2] = sp[2]
        else:
            merged.append(list(sp))
    out: list[Run] = []
    for i, (m, i0, i1) in enumerate(merged):
        a = lo if i == 0 else (ss[i0 - 1] + ss[i0]) / 2
        c = hi if i == len(merged) - 1 else (ss[i1] + ss[i1 + 1]) / 2
        out.append(Run(m if m == "closed" or c - a >= MIN_KEEP_M else "drop", a, c))
    return out


def split_piece(
    b: Bundle,
    kind: str,
    lo: float,
    hi: float,
    z: float,
    thick: float,
    step: float,
    caps: tuple[bool, bool],
    ground: Ground,
) -> tuple[list[Viaduct], list[tuple[float, float]]]:
    runs = clearance_runs(b, lo, hi, z, thick, ground)
    out: list[Viaduct] = []
    spans: list[tuple[float, float]] = []
    for i, r in enumerate(runs):
        if r.mode in ("closed", "drop"):
            continue
        before = i > 0 and runs[i - 1].mode == "closed"
        after = i < len(runs) - 1 and runs[i + 1].mode == "closed"
        first, last = i == 0, i == len(runs) - 1
        cap = (caps[0] and first, caps[1] and last)
        v = piece(b, kind, r.lo, r.hi, z, step, cap)
        out.append(
            replace(v, mode="retain" if r.mode == "retain" else "open", portal=(before, after))
        )
        spans.append((r.lo, r.hi))
    return out, spans


def live_intervals(pieces: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for lo, hi in sorted(pieces):
        if out and lo <= out[-1][1] + 1e-6:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out
