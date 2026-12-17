import math

Pt = tuple[float, float]

HALF_L = 5.25
HW = 1.23
FLOOR_Z = 0.32
SKIRT_Z = 0.42
ROOF_Z = 2.88
WHEEL_R = 0.5
ARCH_R = 0.62
WHEEL_YS = (-3.4, 3.2)
FW = 0.74
TAPER_FROM = 4.85


def taper(y: float) -> float:
    return min(1.0, max(0.0, (abs(y) - TAPER_FROM) / (HALF_L - TAPER_FROM)))


def half_width(y: float) -> float:
    s = taper(y)
    return HW - (0.28 * s**2 if y < 0 else 0.18 * s**3)


def top_z(y: float) -> float:
    s = taper(y)
    return ROOF_Z - (0.32 * s**1.6 if y < 0 else 0.10 * s**2)


def sill_z(y: float) -> float:
    z = SKIRT_Z + 0.18 * taper(y)
    for cy in WHEEL_YS:
        dy = abs(y - cy)
        if dy <= ARCH_R:
            z = max(z, WHEEL_R + math.sqrt(ARCH_R**2 - dy * dy))
    return z


def body_stations() -> list[float]:
    ys = [-HALF_L + e for e in (0.0, 0.03, 0.1, 0.2, 0.3, 0.4)]
    ys += [HALF_L - e for e in (0.0, 0.03, 0.1, 0.2, 0.3, 0.4)]
    ys += [-4.2, -2.0, -1.2, 0.8, 1.8, 4.2]
    for cy in WHEEL_YS:
        ys += [cy - ARCH_R - 0.02, cy + ARCH_R + 0.02]
        ys += [cy - ARCH_R * math.cos(math.pi * i / 12) for i in range(13)]
    out: list[float] = []
    for y in sorted(ys):
        if not out or y - out[-1] > 0.012:
            out.append(round(y, 4))
    return out


def body_ring(y: float) -> list[Pt]:
    hw, zt, zb, s = half_width(y), top_z(y), sill_z(y), taper(y)
    fw = min(FW, hw - 0.2)
    rec = 0.07 * (1 - s)
    zlo = max(1.26, zb + 0.1)
    zhi = min(2.5, zt - 0.32)
    belly = 0.14 * min(1.0, max(0.0, (zlo - 0.05 - zb) / 0.8))
    right = [
        (fw, FLOOR_Z),
        (fw, zb),
        (hw - 0.05 - belly, zb),
        (hw, zlo - 0.05),
        (hw, zlo),
        (hw - rec, zlo + 0.06),
        (hw - rec, zhi),
        (hw, zhi + 0.06),
        (hw - 0.06, zt - 0.2),
        (hw - 0.2, zt - 0.07),
        (hw - 0.55, zt),
        (0.0, zt + 0.14),
    ]
    return right + [(-x, z) for x, z in reversed(right[:-1])]
