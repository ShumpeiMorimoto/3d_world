from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._span import arc_pts, arch_z, profile, strip
from your_package.bl.coded.spec import Spec

SPEC = Spec("bridge_stone", "structure", (9.0, 2.8, 2.5))
L, ZE, ZM, W = 9.0, 0.9, 1.5, 2.6


def build(k: Kit) -> None:
    top = profile(L, ZE, ZM, 0.0, 0.0, 8)[:9]
    arc = [(x, z) for x, z in arc_pts(2.9, 0.85, 8)]
    body = [(-L / 2, 0.0), *top, (L / 2, 0.0), *arc]
    k.extrude(body, "xz", -W / 2, W / 2, "stone")
    ring = [(x * 1.0, z) for x, z in arc_pts(3.35, 1.2, 8)] + [
        (x, z) for x, z in reversed(arc_pts(2.9, 0.85, 8))
    ]
    for sy in (-1, 1):
        k.extrude(ring, "xz", sy * (W / 2) - 0.04 + 0.04 * sy, sy * (W / 2) + 0.06 * sy, "rock_dk")
        strip(k, profile(L, ZE, ZM, -0.02, 0.55), sy * (W / 2 - 0.2), 0.4, "rock_dk")
        strip(k, profile(L - 0.6, ZE, ZM, -0.52, 0.75, 6), sy * (W / 2 - 0.2), 0.46, "snow")
    strip(k, profile(L - 1.0, ZE, ZM, -0.02, 0.12, 6), 0.0, W - 1.2, "snow")
    for i in range(6):
        x = -3.5 + i * 1.4
        k.box(x, 0, arch_z(x, L, ZE, ZM) - 0.02, 0.1, W - 0.6, 0.05, "rock_dk")
