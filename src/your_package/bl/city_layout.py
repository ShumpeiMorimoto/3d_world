import random
from dataclasses import dataclass

AVENUE_HALF = 7.0
STREET_HALF = 3.75
SIDEWALK = 3.0
BLOCK_W = 80.0
BLOCK_D = 70.0
ALLEY = 1.0
MIN_TIER = 9.0
RING = 2
FACADE_CYCLE = (0, 5, 1, 4, 2, 3, 6)
# indices into city_materials.FACADE_IDS
STREET_FACADE_BANNED = {
    0: "Facade012 pink brick wall, graffiti-like windows",
    1: "Facade013 brown brick wall, graffiti-like windows",
    2: "Facade014 pink brick wall",
    4: "Facade016 dark red brick wall, graffiti-like windows",
    5: "Facade017 colorful graffiti-like windows",
    6: "Facade018A red brick wall",
    8: "Facade020A brown brick piers",
}
STREET_FACADE_CYCLE = (3, 7)
SIDES = ("W", "E", "S", "N")


@dataclass(frozen=True)
class Rect:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def d(self) -> float:
        return self.y1 - self.y0

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2

    def inset(self, w: float, e: float, s: float, n: float) -> "Rect":
        return Rect(self.x0 + w, self.y0 + s, self.x1 - e, self.y1 - n)

    def grow(self, m: float) -> "Rect":
        return Rect(self.x0 - m, self.y0 - m, self.x1 + m, self.y1 + m)

    def overlaps(self, o: "Rect", eps: float = 1e-6) -> bool:
        return (
            self.x0 < o.x1 - eps
            and o.x0 < self.x1 - eps
            and self.y0 < o.y1 - eps
            and o.y0 < self.y1 - eps
        )

    def contains(self, o: "Rect", eps: float = 1e-6) -> bool:
        return (
            self.x0 - eps <= o.x0
            and self.y0 - eps <= o.y0
            and o.x1 <= self.x1 + eps
            and o.y1 <= self.y1 + eps
        )


@dataclass(frozen=True)
class Block:
    sx: int
    sy: int
    nx: int
    ny: int
    rect: Rect

    @property
    def central(self) -> bool:
        return self.nx == 0 and self.ny == 0


@dataclass(frozen=True)
class Tier:
    rect: Rect
    z0: float
    z1: float


@dataclass(frozen=True)
class RoofUnit:
    rect: Rect
    height: float


@dataclass(frozen=True)
class Tower:
    block: Block
    lot: Rect
    tiers: tuple[Tier, ...]
    street_sides: tuple[str, ...]
    facade: int
    roof_units: tuple[RoofUnit, ...]

    @property
    def height(self) -> float:
        return self.tiers[-1].z1

    @property
    def central(self) -> bool:
        return self.block.central


@dataclass(frozen=True)
class Furniture:
    kind: str
    x: float
    y: float
    rot_deg: float


@dataclass(frozen=True)
class CityPlan:
    blocks: tuple[Block, ...]
    towers: tuple[Tower, ...]
    furniture: tuple[Furniture, ...]
    extent_x: float
    extent_y: float


def _span(n: int, near: float, length: float, gap: float) -> tuple[float, float]:
    x0 = near + n * (length + gap)
    return x0, x0 + length


def make_blocks(ring: int = RING) -> list[Block]:
    ax = AVENUE_HALF + SIDEWALK
    sy_ = STREET_HALF + SIDEWALK
    blocks = []
    for sx in (1, -1):
        for sy in (1, -1):
            for nx in range(ring + 1):
                for ny in range(ring + 1):
                    a0, a1 = _span(nx, ax, BLOCK_W, 2 * ax)
                    b0, b1 = _span(ny, sy_, BLOCK_D, 2 * sy_)
                    xs = sorted((sx * a0, sx * a1))
                    ys = sorted((sy * b0, sy * b1))
                    blocks.append(Block(sx, sy, nx, ny, Rect(xs[0], ys[0], xs[1], ys[1])))
    return blocks


def _lots(rng: random.Random, block: Block) -> list[Rect]:
    r = block.rect
    if block.central:
        fx, fy = rng.uniform(0.4, 0.6), rng.uniform(0.4, 0.6)
        xm, ym = r.x0 + r.w * fx, r.y0 + r.d * fy
        return [
            Rect(r.x0, r.y0, xm, ym),
            Rect(xm, r.y0, r.x1, ym),
            Rect(r.x0, ym, xm, r.y1),
            Rect(xm, ym, r.x1, r.y1),
        ]
    xm = r.x0 + r.w * rng.uniform(0.4, 0.6)
    return [Rect(r.x0, r.y0, xm, r.y1), Rect(xm, r.y0, r.x1, r.y1)]


def _street_sides(lot: Rect, block: Rect) -> tuple[str, ...]:
    out = []
    if abs(lot.x0 - block.x0) < 1e-6:
        out.append("W")
    if abs(lot.x1 - block.x1) < 1e-6:
        out.append("E")
    if abs(lot.y0 - block.y0) < 1e-6:
        out.append("S")
    if abs(lot.y1 - block.y1) < 1e-6:
        out.append("N")
    return tuple(out)


def _footprint(lot: Rect, street: tuple[str, ...]) -> Rect:
    m = {s: (0.0 if s in street else ALLEY) for s in SIDES}
    return lot.inset(m["W"], m["E"], m["S"], m["N"])


def _tiers(rng: random.Random, base: Rect, height: float, tall: bool) -> tuple[Tier, ...]:
    h0 = height * rng.uniform(0.45, 0.62)
    h1 = h0 + (height - h0) * rng.uniform(0.4, 0.6)
    tiers = [Tier(base, 0.0, h0)]
    rect = base
    for z0, z1 in ((h0, h1), (h1, height)):
        if not tall or z1 - z0 < 6.0:
            continue
        s = rng.uniform(2.5, 5.0)
        a = rng.uniform(0.3, 1.0)
        nxt = rect.inset(s * a, s * (2 - a), s * rng.uniform(0.4, 1.6), s * rng.uniform(0.4, 1.6))
        if nxt.w < MIN_TIER or nxt.d < MIN_TIER:
            continue
        tiers.append(Tier(nxt, z0, z1))
        rect = nxt
    last = tiers[-1]
    tiers[-1] = Tier(last.rect, last.z0, height)
    if len(tiers) > 1:
        tiers[0] = Tier(base, 0.0, tiers[1].z0)
    else:
        tiers[0] = Tier(base, 0.0, height)
    return tuple(tiers)


def _roof_units(rng: random.Random, top: Rect) -> tuple[RoofUnit, ...]:
    units = []
    for _ in range(rng.randint(2, 4)):
        w, d = rng.uniform(2.5, 6.0), rng.uniform(2.5, 6.0)
        if top.w < w + 3 or top.d < d + 3:
            continue
        x = rng.uniform(top.x0 + 1.5, top.x1 - 1.5 - w)
        y = rng.uniform(top.y0 + 1.5, top.y1 - 1.5 - d)
        units.append(RoofUnit(Rect(x, y, x + w, y + d), rng.uniform(1.5, 4.0)))
    return tuple(units)


def plan_towers(rng: random.Random, blocks: list[Block]) -> list[Tower]:
    towers: list[Tower] = []
    counter = 0
    street_counter = 0
    for block in blocks:
        for lot in _lots(rng, block):
            street = _street_sides(lot, block.rect)
            base = _footprint(lot, street)
            height = rng.uniform(40.0, 160.0) if block.central else rng.uniform(50.0, 210.0)
            tiers = _tiers(rng, base, height, tall=height > 55.0)
            if block.nx == 0 or block.ny == 0:
                facade = STREET_FACADE_CYCLE[street_counter % len(STREET_FACADE_CYCLE)]
                street_counter += 1
            else:
                facade = FACADE_CYCLE[counter % len(FACADE_CYCLE)]
                counter += 1
            towers.append(
                Tower(
                    block,
                    lot,
                    tiers,
                    street,
                    facade,
                    _roof_units(rng, tiers[-1].rect),
                )
            )
    return towers


def _along(coord_ranges: list[tuple[float, float]], lo: float, hi: float, step: float, off: float):
    n = int((hi - lo) / step)
    for i in range(n + 1):
        c = lo + off + i * step
        if any(a + 1.5 <= c <= b - 1.5 for a, b in coord_ranges):
            yield c


def plan_furniture(blocks: list[Block], reach: float = 125.0) -> list[Furniture]:
    central = [b for b in blocks if b.nx <= 1 or b.ny <= 1]
    x_ranges = sorted({(b.rect.x0, b.rect.x1) for b in central})
    y_ranges = sorted({(b.rect.y0, b.rect.y1) for b in central})
    y_ranges = [r for r in y_ranges if abs(r[0]) < reach and abs(r[1]) < reach + 80]
    x_ranges = [r for r in x_ranges if abs(r[0]) < reach and abs(r[1]) < reach + 80]
    out: list[Furniture] = []
    ax, sx_ = AVENUE_HALF, STREET_HALF
    for side in (1, -1):
        for y in _along(y_ranges, -reach, reach, 30.0, 4.0):
            out.append(Furniture("lamp", side * (ax + 0.6), y, 0.0 if side > 0 else 180.0))
        for y in _along(y_ranges, -reach, reach, 30.0, 19.0):
            out.append(Furniture("hydrant", side * (ax + 0.7), y, 0.0))
        for y in _along(y_ranges, -reach, reach, 30.0, 12.0):
            out.append(Furniture("trash", side * (ax + 0.8), y, 0.0))
        for y in _along(y_ranges, -reach, reach, 60.0, 25.0):
            out.append(Furniture("bench", side * (ax + 1.6), y, -90.0 if side > 0 else 90.0))
        for x in _along(x_ranges, -reach, reach, 30.0, 4.0):
            out.append(Furniture("lamp", x, side * (sx_ + 0.6), 90.0 if side > 0 else 270.0))
        for x in _along(x_ranges, -reach, reach, 40.0, 17.0):
            out.append(Furniture("utility_box", x, side * (sx_ + 2.6), 0.0))
        for x in _along(x_ranges, -reach, reach, 40.0, 29.0):
            out.append(Furniture("trash", x, side * (sx_ + 0.8), 0.0))
    return out


def plan_city(seed: int, ring: int = RING) -> CityPlan:
    rng = random.Random(seed)
    blocks = make_blocks(ring)
    towers = plan_towers(rng, blocks)
    ex = max(b.rect.x1 for b in blocks) + SIDEWALK + 2 * (AVENUE_HALF + SIDEWALK)
    ey = max(b.rect.y1 for b in blocks) + SIDEWALK + 2 * (STREET_HALF + SIDEWALK)
    return CityPlan(tuple(blocks), tuple(towers), tuple(plan_furniture(blocks)), ex, ey)
