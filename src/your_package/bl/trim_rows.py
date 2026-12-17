from dataclasses import dataclass

SHEET_W = 1024
SHEET_H = 2816
SCALE = 2
GUTTER = 2


@dataclass(frozen=True, slots=True)
class TrimRow:
    name: str
    y0: int
    px_h: int
    span_m: float
    height_m: float
    cell_m: float | None

    @property
    def y1(self) -> int:
        return self.y0 + self.px_h

    @property
    def period_px(self) -> int:
        cell = self.cell_m if self.cell_m is not None else self.span_m
        return round(SHEET_W * cell / self.span_m)

    def contains_v(self, sheet_v: float) -> bool:
        lo, hi = 1.0 - self.y1 / SHEET_H, 1.0 - self.y0 / SHEET_H
        return lo - 1e-9 <= sheet_v <= hi + 1e-9

    def sheet_uv(self, tex_m: float, v: float) -> tuple[float, float]:
        return tex_m / self.span_m, 1.0 - (self.y1 - v * self.px_h) / SHEET_H


CURTAIN_FLOORS = 4
CURTAIN_FLOOR_M = 3.6
CURTAIN_H = CURTAIN_FLOORS * CURTAIN_FLOOR_M

SPECS: tuple[tuple[str, int, float, float, float | None], ...] = (
    ("wall_tile", 64, 48.0, 3.0, None),
    ("wall_panel", 64, 48.0, 3.0, None),
    ("wall_paint", 64, 48.0, 3.0, None),
    ("win_sash", 144, 12.0, 1.7, 3.0),
    ("win_ribbon", 144, 12.0, 1.7, 3.0),
    ("shop_glass", 160, 16.0, 2.5, 4.0),
    ("shop_shutter", 160, 16.0, 2.5, 4.0),
    ("shop_door", 160, 16.0, 2.5, 4.0),
    ("com_ribbon", 128, 24.0, 2.4, 6.0),
    ("pan_win", 176, 9.6, 2.7, 2.4),
    ("low_win", 144, 10.0, 1.7, 2.5),
    ("tw_fine", 176, 48.0, CURTAIN_H, 3.0),
    ("tw_mid", 176, 64.0, CURTAIN_H, 4.0),
    ("tw_wide", 176, 48.0, CURTAIN_H, 6.0),
    ("sign_band_a", 52, 16.0, 0.8125, 2.0),
    ("sign_band_b", 52, 16.0, 0.8125, 2.0),
    ("sign_board_a", 128, 25.6, 3.2, 6.4),
    ("sign_board_b", 128, 25.6, 3.2, 6.4),
    ("sign_inner_a", 64, 25.6, 1.6, 4.0),
    ("sign_inner_b", 64, 25.6, 1.6, 4.0),
    ("sign_tall", 256, 16.0, 4.0, 1.0),
)


def _layout() -> dict[str, TrimRow]:
    rows: dict[str, TrimRow] = {}
    y = GUTTER
    for name, px_h, span, height, cell in SPECS:
        rows[name] = TrimRow(name, y, px_h, span, height, cell)
        y += px_h + 2 * GUTTER
    assert y <= SHEET_H
    return rows


ROWS = _layout()
WALL_ROWS = ("wall_tile", "wall_panel", "wall_paint")
WINDOW_ROWS = ("win_sash", "win_ribbon")
SHOP_ROWS = ("shop_glass", "shop_shutter", "shop_door")
SIGN_BAND_ROWS = ("sign_band_a", "sign_band_b")
SIGN_BOARD_ROWS = ("sign_board_a", "sign_board_b")
SIGN_INNER_ROWS = ("sign_inner_a", "sign_inner_b")
SIGN_TALL_ROW = "sign_tall"
CURTAIN_ROWS = (("tw_fine", 3.5), ("tw_mid", 5.0), ("tw_wide", 99.0))
