from your_package.shot_review.grid import Grid

SKY_MIN_LUMA = 0.5
SKY_MAX_STEP = 6


def luma(r: int, g: int, b: int) -> float:
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def saturation(r: int, g: int, b: int) -> float:
    hi = max(r, g, b)
    return 0.0 if hi == 0 else (hi - min(r, g, b)) / hi


def sky_mask(grid: Grid) -> list[bool]:
    w, h = grid.width, grid.height
    px = [grid.rgb[i * 3 : i * 3 + 3] for i in range(w * h)]
    light = [luma(p[0], p[1], p[2]) >= SKY_MIN_LUMA for p in px]
    sky = [False] * (w * h)
    stack = [x for x in range(w) if light[x]]
    for i in stack:
        sky[i] = True
    while stack:
        i = stack.pop()
        x, y = i % w, i // w
        for j in (
            i - 1 if x else -1,
            i + 1 if x < w - 1 else -1,
            i - w if y else -1,
            i + w if y < h - 1 else -1,
        ):
            if (
                j >= 0
                and light[j]
                and not sky[j]
                and max(abs(a - b) for a, b in zip(px[i], px[j], strict=True)) <= SKY_MAX_STEP
            ):
                sky[j] = True
                stack.append(j)
    return sky
