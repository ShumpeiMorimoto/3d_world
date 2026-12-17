from your_package.shot_review.grid import Grid

LEVELS_SHIFT = 5


def flat_fraction(grid: Grid, skip: list[bool] | None = None, shift: int = LEVELS_SHIFT) -> float:
    w, h = grid.width, grid.height
    key = [
        (grid.rgb[i * 3] >> shift, grid.rgb[i * 3 + 1] >> shift, grid.rgb[i * 3 + 2] >> shift)
        for i in range(w * h)
    ]
    seen = [skip[i] if skip is not None else False for i in range(w * h)]
    best = 0
    for start in range(w * h):
        if seen[start]:
            continue
        seen[start] = True
        stack = [start]
        size = 0
        while stack:
            i = stack.pop()
            size += 1
            x, y = i % w, i // w
            for j in (
                i - 1 if x else -1,
                i + 1 if x < w - 1 else -1,
                i - w if y else -1,
                i + w if y < h - 1 else -1,
            ):
                if j >= 0 and not seen[j] and key[j] == key[i]:
                    seen[j] = True
                    stack.append(j)
        best = max(best, size)
    return best / (w * h)
