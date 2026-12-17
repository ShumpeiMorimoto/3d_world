from your_package.bl.coded.prim import Kit


def vending(k: Kit, body: str, label: str) -> None:
    k.box(0, 0, 0, 0.8, 0.74, 0.08, "graphite")
    k.box(0, 0, 0.08, 0.78, 0.72, 1.77, body, bevel=0.03)
    k.box(-0.08, -0.37, 0.95, 0.56, 0.03, 0.78, "glass_dk")
    for row in range(3):
        for col in range(4):
            c = label if (row + col) % 2 else "pearl"
            k.box(-0.28 + 0.15 * col, -0.395, 1.07 + 0.22 * row, 0.1, 0.02, 0.16, c)
    k.box(-0.08, -0.37, 1.76, 0.56, 0.03, 0.12, "pearl")
    k.box(0.3, -0.37, 1.1, 0.14, 0.03, 0.5, "steel")
    k.box(0.3, -0.385, 1.45, 0.08, 0.02, 0.08, label)
    k.box(0.0, -0.37, 0.2, 0.6, 0.03, 0.22, "graphite")
    k.box(0.3, -0.385, 0.75, 0.1, 0.02, 0.1, "graphite")
