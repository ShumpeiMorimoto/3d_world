from your_package.osm.raster import Canvas, Color

PxPoint = tuple[float, float]


class RowCanvas:
    def __init__(self, cv: Canvas, y0: int, w: int, h: int, scale: int = 1) -> None:
        self.cv = cv
        self.y0 = y0
        self.w = w
        self.h = h
        self.scale = scale

    def rect(self, x: int, y: int, w: int, h: int, color: Color) -> None:
        xa, ya = max(0, x), max(0, y)
        xb, yb = min(self.w, x + w), min(self.h, y + h)
        if xb > xa and yb > ya:
            k = self.scale
            self.cv.rect(xa * k, (self.y0 + ya) * k, (xb - xa) * k, (yb - ya) * k, color)

    def poly(self, pts: list[PxPoint], color: Color) -> None:
        k = self.scale
        self.cv.fill_polygon([(x * k, (self.y0 + y) * k) for x, y in pts], color)


def shade(a: int, b: int, n: int) -> int:
    return ((a * 73856093) ^ (b * 19349663)) % n
