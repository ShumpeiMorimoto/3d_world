import random
from dataclasses import dataclass

from your_package.bl.facade_grid import FacePlan, bay_opening_u

NAMES = (
    "ベーカリー",
    "珈琲店",
    "花の店",
    "文具店",
    "薬局",
    "古本",
    "洋品店",
    "和菓子",
    "理容室",
    "雑貨店",
    "果物店",
    "弁当",
    "写真館",
    "BAKERY",
    "CAFE",
    "BOOKS",
)
STICKERS = ("営業中", "10:00-20:00", "OPEN", "本日営業")
Color = tuple[float, float, float]


@dataclass(frozen=True)
class SignPalette:
    board: Color
    letters: Color
    lit: bool


PALETTES = (
    SignPalette((0.03, 0.12, 0.08), (0.9, 0.85, 0.7), False),
    SignPalette((0.33, 0.03, 0.04), (0.92, 0.9, 0.86), False),
    SignPalette((0.03, 0.06, 0.16), (0.9, 0.9, 0.92), False),
    SignPalette((0.82, 0.8, 0.72), (0.4, 0.05, 0.05), True),
    SignPalette((0.65, 0.46, 0.07), (0.04, 0.04, 0.04), False),
    SignPalette((0.05, 0.05, 0.06), (0.78, 0.6, 0.2), False),
    SignPalette((0.88, 0.88, 0.88), (0.05, 0.2, 0.5), True),
)
BOLDS = (0.0, 0.02, 0.045)
GLASS_COLS = 3
SIGN_MARGIN = 0.05


@dataclass(frozen=True)
class Sign:
    u0: float
    u1: float
    text: str
    palette: int
    bold: float
    sticker: str | None
    sticker_u: float
    sticker_v: float


def pane_center(u0: float, u1: float, col: int, cols: int = GLASS_COLS) -> float:
    return u0 + (u1 - u0) * (col + 0.5) / cols


def plan_signs(plan: FacePlan, seed: int) -> list[Sign]:
    rng = random.Random(seed)
    names = list(NAMES)
    rng.shuffle(names)
    palettes = list(range(len(PALETTES)))
    rng.shuffle(palettes)
    out: list[Sign] = []
    for bay, kind in enumerate(plan.ground):
        if kind not in ("shop", "shop_door"):
            continue
        u0, u1 = bay_opening_u(bay)
        sticker = rng.choice(STICKERS) if rng.random() < 0.6 else None
        col = rng.choice((0, GLASS_COLS - 1))
        out.append(
            Sign(
                u0 + SIGN_MARGIN,
                u1 - SIGN_MARGIN,
                names[len(out) % len(names)],
                palettes[len(out) % len(palettes)],
                rng.choice(BOLDS),
                sticker,
                pane_center(u0, u1, col),
                rng.uniform(0.85, 1.5),
            )
        )
    return out
