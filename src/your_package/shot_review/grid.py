from dataclasses import dataclass


@dataclass(frozen=True)
class Grid:
    width: int
    height: int
    rgb: bytes

    def pixel(self, x: int, y: int) -> tuple[int, int, int]:
        i = (y * self.width + x) * 3
        return self.rgb[i], self.rgb[i + 1], self.rgb[i + 2]


def box_shrink(width: int, height: int, rgb: bytes, target_w: int) -> Grid:
    if width <= target_w:
        return Grid(width, height, rgb)
    tw = target_w
    th = max(1, round(height * tw / width))
    xs = [x * width // tw for x in range(tw + 1)]
    ys = [y * height // th for y in range(th + 1)]
    out = bytearray()
    stride = width * 3
    for oy in range(th):
        y0, y1 = ys[oy], ys[oy + 1]
        acc = [0] * (tw * 3)
        for y in range(y0, y1):
            row = rgb[y * stride : (y + 1) * stride]
            for c in range(3):
                ch = row[c::3]
                for ox in range(tw):
                    acc[ox * 3 + c] += sum(ch[xs[ox] : xs[ox + 1]])
        for ox in range(tw):
            n = (y1 - y0) * (xs[ox + 1] - xs[ox])
            for c in range(3):
                out.append(acc[ox * 3 + c] // n)
    return Grid(tw, th, bytes(out))
