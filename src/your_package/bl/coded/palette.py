# name -> pixel (x, y from top) in Kenney colormap.png (512px), cell centres
PAL: dict[str, tuple[int, int]] = {
    "yellow": (16, 192),
    "orange": (80, 192),
    "red": (144, 192),
    "blue": (208, 192),
    "ice": (272, 192),
    "purple": (336, 192),
    "pink": (400, 192),
    "slate": (16, 320),
    "lav": (80, 320),
    "white": (144, 320),
    "salmon": (208, 320),
    "brown": (272, 320),
    "skin": (336, 320),
    "cream": (400, 320),
    "green": (464, 320),
    "crimson": (16, 448),
    "teal": (80, 448),
    "tan": (144, 448),
    "leaf": (208, 448),
    "clay": (272, 448),
    "dbrown": (336, 448),
    "char": (400, 448),
    "gray": (464, 448),
}
TEX_SIZE = 512

EXTRA_RGB: dict[str, tuple[float, float, float]] = {
    "sakura_pale": (0.97, 0.78, 0.82),
    "kawara": (0.38, 0.42, 0.48),
    "kawara_hi": (0.56, 0.60, 0.64),
    "moss": (0.46, 0.60, 0.30),
    "indigo": (0.20, 0.28, 0.48),
    "plaster": (0.94, 0.92, 0.86),
    "pearl": (0.93, 0.95, 0.97),
    "silver": (0.78, 0.82, 0.86),
    "steel": (0.50, 0.55, 0.62),
    "graphite": (0.22, 0.24, 0.28),
    "navy": (0.13, 0.18, 0.34),
    "glass": (0.45, 0.72, 0.88),
    "glass_dk": (0.22, 0.42, 0.62),
    "cyan": (0.20, 0.85, 0.92),
    "magenta": (0.92, 0.25, 0.65),
    "lime": (0.62, 0.90, 0.25),
    "mint": (0.65, 0.92, 0.80),
    "sand": (0.90, 0.80, 0.58),
    "plank": (0.76, 0.58, 0.38),
    "driftwood": (0.62, 0.50, 0.40),
    "thatch": (0.80, 0.68, 0.36),
    "rope": (0.80, 0.68, 0.46),
    "sail": (0.94, 0.89, 0.76),
    "stone": (0.60, 0.54, 0.48),
    "rock_dk": (0.40, 0.36, 0.34),
    "ochre": (0.74, 0.60, 0.42),
    "palm": (0.20, 0.50, 0.28),
    "palm_hi": (0.38, 0.66, 0.30),
    "snow": (0.88, 0.92, 0.98),
    "snow_sh": (0.66, 0.74, 0.88),
    "log": (0.36, 0.22, 0.16),
    "pine": (0.10, 0.30, 0.22),
    "moss_stone": (0.52, 0.58, 0.46),
    "ruin_gray": (0.64, 0.63, 0.56),
    "ruin_dk": (0.33, 0.36, 0.31),
    "olive": (0.64, 0.66, 0.26),
    "jade": (0.20, 0.55, 0.50),
    "jungle_dk": (0.16, 0.32, 0.14),
    "vine": (0.30, 0.46, 0.18),
    "mud": (0.46, 0.40, 0.26),
    "bark": (0.46, 0.32, 0.22),
    "ruin_lt": (0.78, 0.76, 0.66),
    "ruin_sand": (0.72, 0.61, 0.44),
    "ruin_warm": (0.57, 0.50, 0.39),
    "canvas": (0.62, 0.57, 0.38),
    "bronze": (0.46, 0.36, 0.22),
    "uguisu": (0.56, 0.76, 0.20),
    "asphalt": (0.09, 0.09, 0.10),
    "pave_mid": (0.40, 0.40, 0.39),
    "pave_warm": (0.48, 0.43, 0.37),
    "curb": (0.72, 0.72, 0.70),
    "win_dk": (0.09, 0.12, 0.18),
    "wall_lt": (0.66, 0.66, 0.64),
    "paint_lt": (0.46, 0.74, 0.64),
    "paint": (0.28, 0.56, 0.49),
    "paint_dk": (0.17, 0.35, 0.33),
    "tire": (0.16, 0.16, 0.18),
    "glass_smoke": (0.18, 0.25, 0.33),
    "bus": (0.78, 0.56, 0.30),
    "bus_dk": (0.50, 0.33, 0.20),
    "foliage_lt": (0.58, 0.70, 0.38),
    "foliage": (0.40, 0.55, 0.30),
    "foliage_dk": (0.26, 0.40, 0.26),
    "car_sv_lt": (0.82, 0.84, 0.87),
    "car_sv": (0.66, 0.69, 0.73),
    "car_sv_dk": (0.45, 0.48, 0.53),
    "car_wh_lt": (0.92, 0.93, 0.93),
    "car_wh": (0.82, 0.84, 0.85),
    "car_wh_dk": (0.62, 0.65, 0.68),
    "car_dk_lt": (0.38, 0.40, 0.43),
    "car_dk": (0.27, 0.29, 0.32),
    "car_dk_dk": (0.17, 0.18, 0.21),
    "car_rd_lt": (0.88, 0.32, 0.29),
    "car_rd": (0.74, 0.19, 0.19),
    "car_rd_dk": (0.46, 0.10, 0.13),
    "car_bl_lt": (0.38, 0.57, 0.84),
    "car_bl": (0.23, 0.39, 0.70),
    "car_bl_dk": (0.12, 0.22, 0.46),
    "car_nv_lt": (0.24, 0.32, 0.52),
    "car_nv": (0.15, 0.21, 0.39),
    "car_nv_dk": (0.09, 0.12, 0.26),
    "car_sk_lt": (0.66, 0.83, 0.93),
    "car_sk": (0.47, 0.68, 0.86),
    "car_sk_dk": (0.28, 0.45, 0.63),
    "car_yl_lt": (0.97, 0.84, 0.36),
    "car_yl": (0.90, 0.70, 0.18),
    "car_yl_dk": (0.62, 0.45, 0.10),
    "lamp_amber": (1.0, 0.82, 0.38),
    "chrome": (0.86, 0.88, 0.90),
    "trim_dk": (0.12, 0.13, 0.15),
}
EXTRA_ROWS = (48, 80, 112, 16)
CELLS_PER_BLOCK = 32
LEGACY_CELLS = 64
GRID_COLS, GRID_ROWS, GRID_PITCH = 31, 7, 16


def _legacy_cell(i: int) -> tuple[int, int]:
    block, j = divmod(i, CELLS_PER_BLOCK)
    return 16 + 32 * block + 64 * (j % 8), EXTRA_ROWS[j // 8]


_LEGACY = [_legacy_cell(i) for i in range(LEGACY_CELLS)]
_FREE = [
    (16 + GRID_PITCH * m, 16 + GRID_PITCH * n)
    for n in range(GRID_ROWS)
    for m in range(GRID_COLS)
    if (16 + GRID_PITCH * m, 16 + GRID_PITCH * n) not in set(_LEGACY)
]
CELLS = _LEGACY + _FREE
CAPACITY = len(CELLS)
assert len(EXTRA_RGB) <= CAPACITY, "colormap swatch cells exhausted"
for _i, _name in enumerate(EXTRA_RGB):
    PAL[_name] = CELLS[_i]
NAMES = tuple(PAL)
