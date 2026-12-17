from your_package.bl.coded.prim import Kit

CAN_COLORS = ("pearl", "cyan", "yellow")
Y_FRONT = -0.37


def vending(k: Kit, body: str, accent: str) -> None:
    k.box(0, 0, 0, 0.78, 0.7, 0.1, "graphite", bevel=0.012)
    side = [
        (-0.36, 0.1),
        (0.36, 0.1),
        (0.36, 1.76),
        (0.31, 1.83),
        (-0.2, 1.85),
        (-0.33, 1.81),
        (-0.37, 1.74),
        (-0.37, 0.16),
    ]
    k.extrude(side, "yz", -0.39, 0.39, body, bevel=0.02)
    k.box(-0.1, Y_FRONT - 0.005, 1.0, 0.58, 0.03, 0.74, "glass_dk", bevel=0.01)
    for row in range(3):
        for col in range(4):
            c = CAN_COLORS[(row + col) % 3] if (row + col) % 2 else accent
            k.cyl(-0.3 + 0.14 * col, -0.405, 1.08 + 0.22 * row, 0.03, 0.14, c, seg=6)
    k.box(-0.1, Y_FRONT - 0.005, 1.74, 0.58, 0.03, 0.08, accent, bevel=0.01)
    k.box(0.3, Y_FRONT - 0.005, 1.0, 0.16, 0.03, 0.74, "steel", bevel=0.01)
    for i in range(4):
        k.box(0.3, Y_FRONT - 0.03, 1.58 + 0.04 * i - 0.02, 0.08, 0.02, 0.025, CAN_COLORS[i % 3])
    k.box(0.3, Y_FRONT - 0.03, 1.3, 0.1, 0.02, 0.03, "graphite")
    k.box(0.3, Y_FRONT - 0.03, 1.12, 0.08, 0.02, 0.1, "graphite")
    k.box(0.0, Y_FRONT - 0.005, 0.2, 0.62, 0.03, 0.24, "graphite", bevel=0.01)
    k.box(0.0, Y_FRONT - 0.02, 0.24, 0.5, 0.02, 0.15, "steel", bevel=0.008)
