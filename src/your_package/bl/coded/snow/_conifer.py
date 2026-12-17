from your_package.bl.coded.prim import Kit


def conifer(k: Kit, h: float, r: float, tiers: int, trunk: float, trunk_r: float) -> None:
    k.cyl(0, 0, 0, trunk_r, trunk + 0.3, "log", seg=6, r2=trunk_r * 0.7)
    step = (h - trunk) / (tiers + 0.55)
    th = step * 1.55
    for i in range(tiers):
        z = trunk + i * step
        ri = r * (1 - 0.72 * i / max(tiers - 1, 1))
        k.cyl(0, 0, z, ri, th, "pine" if i % 2 == 0 else "palm", seg=8, r2=0.05)
        t0 = 0.36
        rs = (ri + (0.05 - ri) * t0) * 1.05
        k.cyl(0, 0, z + t0 * th, rs, th * (1 - t0) + 0.04, "snow", seg=8, r2=0.04)
