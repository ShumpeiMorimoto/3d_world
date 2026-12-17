from your_package.bl.coded.fine._shapes2d import rrect
from your_package.bl.coded.fine._train_def import TrainDef, stations
from your_package.bl.coded.prim import Kit


def shell(k: Kit, d: TrainDef, cab: bool) -> None:
    ys, rings = stations(d, cab)
    low = d.band if d.lofted_band else d.skirt
    cut = d.band_z + d.band_h + 0.02 if d.lofted_band else d.z0 + 0.42
    k.loft(rings, ys, d.body, tiers=(d.roof, d.body, low), split=(0.6, cut))


def hood(k: Kit, d: TrainDef, y_sign: int) -> None:
    half = d.length / 2
    z0, z1 = d.z0 + 0.3, d.sh - 0.05
    w = 0.78
    ys = [y_sign * (half - 0.12), y_sign * (half - 0.04), y_sign * half]
    sizes = [(w, z0, z1, 0.18), (w + 0.05, z0 - 0.04, z1 + 0.04, 0.2), (w - 0.02, z0, z1, 0.18)]
    rings = [rrect(-a, a, b, c, r) for a, b, c, r in sizes]
    k.loft(rings, ys, d.door)
    k.box(0, y_sign * (half - 0.005), z0 + 0.2, 1.0, 0.03, z1 - z0 - 0.4, d.body_dark)
    k.box(0, y_sign * (half - 0.005), z0 + 0.2, 0.03, 0.04, z1 - z0 - 0.4, d.trim)
    k.box(0, y_sign * (half - 0.01), z0 - 0.02, 1.2, 0.07, 0.1, d.trim)
