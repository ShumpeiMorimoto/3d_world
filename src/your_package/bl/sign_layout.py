import random
from dataclasses import dataclass

from your_package.bl.city_layout import CityPlan, Tower

PALETTE: dict[str, tuple[float, float, float]] = {
    "magenta": (1.0, 0.04, 0.5),
    "cyan": (0.02, 0.7, 1.0),
    "amber": (1.0, 0.45, 0.03),
    "green": (0.08, 1.0, 0.22),
}
COLOR_NAMES = tuple(PALETTE)
LATIN = ("HOTEL", "BAR", "24H", "NOVA", "CAFE", "CLUB", "SUSHI", "MOTEL", "GAME", "DINER", "HYPER")
JAPANESE = ("ラーメン", "薬", "電脳", "酒場", "居酒屋", "喫茶")
OUTWARD = {"W": (-1.0, 0.0), "E": (1.0, 0.0), "S": (0.0, -1.0), "N": (0.0, 1.0)}
END_MARGIN = 1.5
MIN_Z = 5.0
GAP = 0.8


@dataclass(frozen=True)
class SignSpec:
    kind: str
    tower: int
    side: str
    wall: float
    along: float
    z0: float
    z1: float
    width: float
    text: str
    color: str
    accent: str
    stacked: bool
    light: bool

    @property
    def height(self) -> float:
        return self.z1 - self.z0


def side_geometry(tower: Tower, side: str) -> tuple[float, float, float]:
    r = tower.tiers[0].rect
    if side in ("W", "E"):
        return (r.x0 if side == "W" else r.x1, r.y0, r.y1)
    return (r.y0 if side == "S" else r.y1, r.x0, r.x1)


def _overlaps(
    taken: list[tuple[float, float, float, float]], a0: float, a1: float, z0: float, z1: float
) -> bool:
    return any(
        a0 < t1 + GAP and t0 - GAP < a1 and z0 < tz1 + GAP and tz0 - GAP < z1
        for t0, t1, tz0, tz1 in taken
    )


def _text(rng: random.Random, max_len: int = 99) -> tuple[str, bool]:
    word = rng.choice([w for w in LATIN + JAPANESE if len(w) <= max_len])
    return word, word in JAPANESE


def _pick_colors(rng: random.Random) -> tuple[str, str]:
    a, b = rng.sample(COLOR_NAMES, 2)
    return a, b


def _try_place(rng, tier_top, a0, a1, kind):
    for _ in range(12):
        text, jp = _text(rng, 4 if kind == "blade" else 99)
        if kind == "board":
            h = rng.uniform(2.0, 2.6)
            w = len(text) * (h * 0.9 if jp else h * 0.62) + 1.6
            z0 = rng.uniform(MIN_Z, min(10.0, tier_top - 1 - h))
            span = w
        elif kind == "blade":
            h = rng.uniform(5.0, 8.5)
            w = 1.5
            z0 = rng.uniform(MIN_Z + 0.5, max(MIN_Z + 0.6, min(15.0, tier_top - 1 - h)))
            span = 0.4
        else:
            h = rng.uniform(5.0, 6.5)
            w = rng.uniform(8.0, 11.0)
            z0 = rng.uniform(9.0, max(9.1, tier_top - 1 - h))
            span = w
        if a1 - a0 < span + 2 * END_MARGIN or z0 + h > tier_top - 1:
            continue
        if kind == "blade":
            along = a0 + END_MARGIN + 0.5 if rng.random() < 0.5 else a1 - END_MARGIN - 0.5
        else:
            along = rng.uniform(a0 + END_MARGIN + span / 2, a1 - END_MARGIN - span / 2)
        yield text, jp, along, z0, h, w, span


def plan_signs(plan: CityPlan, seed: int, light_budget: int) -> list[SignSpec]:
    rng = random.Random(seed)
    specs: list[SignSpec] = []
    for ti, tower in enumerate(plan.towers):
        if not tower.central:
            continue
        top = tower.tiers[0].z1
        for side in tower.street_sides:
            wall, a0, a1 = side_geometry(tower, side)
            taken: list[tuple[float, float, float, float]] = []
            kinds = ["board"]
            if rng.random() < 0.65:
                kinds.append("blade")
            if top >= 20.0 and rng.random() < 0.4:
                kinds.append("vision")
            for kind in kinds:
                for text, _jp, along, z0, h, w, span in _try_place(rng, top, a0, a1, kind):
                    if _overlaps(taken, along - span / 2, along + span / 2, z0, z0 + h):
                        continue
                    taken.append((along - span / 2, along + span / 2, z0, z0 + h))
                    color, accent = _pick_colors(rng)
                    specs.append(
                        SignSpec(
                            kind,
                            ti,
                            side,
                            wall,
                            along,
                            z0,
                            z0 + h,
                            w,
                            text,
                            color,
                            accent,
                            kind == "blade",
                            False,
                        )
                    )
                    break
    ranked = sorted(range(len(specs)), key=lambda i: (specs[i].kind == "blade", -specs[i].width))
    lit = set(ranked[:light_budget])
    return [SignSpec(**{**s.__dict__, "light": i in lit}) for i, s in enumerate(specs)]
