from your_package.bl.coded.prim import Kit
from your_package.bl.coded.snow._span import arch_z, profile, strip
from your_package.bl.coded.spec import Spec

SPEC = Spec("bridge_plank", "structure", (10.6, 2.6, 2.6))
L, ZE, ZM, W = 9.0, 0.8, 1.5, 2.2


def build(k: Kit) -> None:
    strip(k, profile(L, ZE, ZM, 0.3, 0.0), 0.0, W, "plank")
    for sy in (-1, 1):
        strip(k, profile(L, ZE, ZM, 0.45, 0.3), sy * (W / 2 - 0.1), 0.2, "log")
        strip(k, profile(L, ZE, ZM, -0.95, 1.0), sy * (W / 2 - 0.1), 0.14, "log")
        strip(k, profile(L, ZE, ZM, -1.05, 1.1, 6, 3.9), sy * (W / 2 - 0.1), 0.2, "snow")
        for i in range(7):
            x = -L / 2 + 0.3 + i * (L - 0.6) / 6
            k.box(x, sy * (W / 2 - 0.1), arch_z(x, L, ZE, ZM) - 0.2, 0.2, 0.2, 1.3, "log")
    for i in range(9):
        x = -3.6 + i * 0.9
        k.box(x, 0, arch_z(x, L, ZE, ZM) - 0.02, 0.08, W, 0.06, "log")
    strip(k, profile(L - 1.2, ZE, ZM, -0.02, 0.14, 6), 0.0, W - 0.5, "snow")
    for sx in (-1, 1):
        k.box(sx * (L / 2 + 0.3), 0, 0, 1.0, W + 0.4, ZE - 0.1, "stone")
        k.box(sx * (L / 2 + 0.3), 0, ZE - 0.1, 1.0, W + 0.4, 0.14, "snow")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * 2.6, sy * (W / 2 - 0.1), 0, 0.3, 0.3, arch_z(2.6, L, ZE, ZM) - 0.3, "log")
