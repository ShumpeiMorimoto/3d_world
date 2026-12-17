from dataclasses import dataclass

from your_package.bl.footprint import Box

SIZES: dict[str, tuple[float, float]] = {
    "andon": (0.66, 0.66),
    "chaya": (7.2, 6.0),
    "chochin": (0.42, 0.95),
    "chozuya": (3.2, 2.5),
    "engai": (1.8, 0.5),
    "haiden": (7.6, 6.1),
    "hinomi": (2.7, 2.7),
    "hokora": (1.45, 1.35),
    "ido": (2.2, 1.6),
    "ishidan": (3.0, 3.15),
    "ishidatami": (2.0, 2.0),
    "ishidourou": (1.0, 0.87),
    "ishigaki": (4.0, 1.2),
    "itabei": (4.0, 0.2),
    "kura": (5.6, 6.6),
    "machiya_a": (6.3, 10.0),
    "machiya_b": (6.7, 10.0),
    "machiya_c": (8.0, 7.0),
    "matsu": (3.8, 2.6),
    "nagayamon": (15.0, 5.5),
    "nobori": (2.36, 0.55),
    "nodategasa": (2.1, 2.1),
    "sakura": (3.8, 3.0),
    "shirakabe_hei": (4.0, 0.55),
    "taikobashi": (8.4, 3.4),
    "ema_kake": (2.7, 0.8),
    "saisenbako": (1.2, 0.9),
    "takegaki": (3.0, 0.2),
    "taru": (0.84, 0.84),
    "tobiishi": (2.86, 0.76),
    "torii": (5.2, 0.55),
    "uekomi": (2.7, 1.4),
    "yatai": (2.7, 1.7),
}
BUILDINGS = frozenset(
    {
        "machiya_a",
        "machiya_b",
        "machiya_c",
        "chaya",
        "kura",
        "nagayamon",
        "hinomi",
        "haiden",
        "hokora",
    }
)
STRUCTURES = frozenset(
    {"itabei", "shirakabe_hei", "ishigaki", "taikobashi", "ishidan", "ido", "chozuya", "torii"}
)
PLANTS = frozenset({"matsu", "sakura", "takegaki", "uekomi"})


@dataclass(frozen=True)
class Item:
    name: str
    x: float
    y: float
    rot_deg: float = 0.0
    z: float = 0.0
    scale: float = 1.0

    @property
    def box(self) -> Box:
        w, d = SIZES[self.name]
        return Box(self.x, self.y, self.rot_deg, w, d)

    @property
    def face_deg(self) -> float:
        return self.rot_deg - 90.0
