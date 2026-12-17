from dataclasses import dataclass

from your_package.bl.footprint import Box

SIZES: dict[str, tuple[float, float, float]] = {
    "antenna": (1.6, 0.6, 8.3),
    "bench": (1.8, 0.6, 0.85),
    "billboard": (14.0, 1.52, 12.3),
    "car_coupe": (2.04, 4.38, 1.75),
    "car_pod": (1.95, 2.7, 1.5),
    "car_sedan": (2.14, 4.88, 2.05),
    "charging_stand": (0.9, 1.0, 1.75),
    "disc_hall": (26.0, 26.0, 17.0),
    "dome_hall": (20.4, 23.1, 18.8),
    "drone": (3.24, 2.79, 1.26),
    "fountain": (8.0, 8.0, 4.1),
    "gate_arch": (14.0, 2.0, 11.0),
    "hedge_trim": (3.0, 1.0, 1.4),
    "housing_a": (15.0, 10.0, 14.0),
    "hoverbike": (1.2, 2.5, 1.15),
    "maglev_car": (3.0, 18.0, 3.7),
    "planter_pot": (1.2, 1.2, 1.5),
    "plaza_steps": (12.0, 6.0, 2.7),
    "robot": (0.85, 0.4, 1.47),
    "roof_green": (6.0, 4.0, 1.4),
    "shop_a": (11.8, 11.4, 12.6),
    "shop_b": (9.6, 9.6, 8.6),
    "sign_board": (1.6, 0.4, 3.2),
    "skywalk": (20.4, 3.4, 7.3),
    "solar_panel": (2.0, 1.2, 1.45),
    "station": (24.0, 16.0, 12.0),
    "street_lamp": (1.5, 0.45, 5.0),
    "street_tree": (3.2, 2.6, 6.5),
    "terminal": (0.9, 0.6, 1.8),
    "tower_bridge": (29.0, 9.5, 53.4),
    "tower_cantilever": (22.4, 12.5, 52.0),
    "tower_podium": (29.0, 21.0, 51.0),
    "tower_round": (14.4, 14.4, 58.0),
    "tower_stepped": (14.5, 12.5, 70.0),
    "tower_stepped_navy": (14.5, 12.5, 70.0),
    "track_span": (12.0, 4.4, 8.8),
    "trash_bin": (0.74, 0.74, 1.02),
    "van_delivery": (2.4, 5.65, 2.4),
    "vending_machine": (1.1, 0.8, 2.0),
}
TOWERS = frozenset(
    {
        "tower_stepped",
        "tower_stepped_navy",
        "tower_round",
        "tower_bridge",
        "tower_cantilever",
        "tower_podium",
    }
)
BUILDINGS = TOWERS | {"shop_a", "shop_b", "housing_a", "station", "dome_hall", "disc_hall"}
CARS = ("car_coupe", "car_sedan", "car_pod", "van_delivery", "hoverbike")
CROWNS = frozenset({"street_tree"})


@dataclass(frozen=True)
class Item:
    name: str
    x: float
    y: float
    rot_deg: float = 0.0
    z: float = 0.0
    row: str = ""

    @property
    def box(self) -> Box:
        w, d, _ = SIZES[self.name]
        return Box(self.x, self.y, self.rot_deg, w, d)

    @property
    def height(self) -> float:
        return SIZES[self.name][2]
