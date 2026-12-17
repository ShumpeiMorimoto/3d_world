import ast
from functools import cache
from pathlib import Path

FINE_PREFIX = "fine/"
FINE_DIR = Path(__file__).resolve().parent / "coded" / "fine"

SWAP: dict[str, str] = {
    "taxi_sedan": "taxi",
    "car_kei": "kei_car",
    "car_van": "van",
    "truck_small": "truck_small",
    "bus_city": "bus",
    "street_tree_a": "street_tree",
    "street_tree_b": "street_tree_small",
    "street_lamp": "lamp_post",
    "bench_plaza": "park_bench",
    "signal_car": "traffic_signal",
    "signal_ped": "ped_signal",
    "guard_rail": "guard_rail",
    "bollard": "bollard",
    "vending_a": "vending_red",
    "vending_b": "vending_white",
    "utility_box": "utility_box",
    "info_board": "info_board",
    "planter_ring": "planter_ring",
    "train_green": "train_green",
    "train_green_cab": "train_green_cab",
    "train_yellow": "train_yellow",
    "subway_entrance": "subway_entrance",
    "police_box": "police_box",
    "street_arch": "street_arch",
    "bike_rack": "bike_rack",
    "station_canopy": "station_canopy",
    "catenary_mast": "catenary_mast",
    "billboard_roof_a": "billboard_frame_a",
    "billboard_roof_b": "billboard_frame_b",
    "billboard_roof_c": "billboard_frame_c",
    "roof_tank": "roof_tank",
    "roof_unit": "roof_unit",
}
SEDANS = ("sedan", "sedan_silver", "sedan_white", "sedan_dark", "sedan_red", "sedan_blue")
TREES = ("street_tree_small", "street_tree", "street_tree_wide")
FINE_USED = tuple(dict.fromkeys((*SWAP.values(), *SEDANS, *TREES)))


def fine_ref(name: str) -> str:
    """World name of a fine asset; the prefix keeps `truck_small` apart from the shibuya theme."""
    return FINE_PREFIX + name


def is_fine(name: str) -> bool:
    return name.startswith(FINE_PREFIX)


def fine_stem(name: str) -> str:
    return name.removeprefix(FINE_PREFIX)


def swapped(old: str) -> str:
    return fine_ref(SWAP[old])


@cache
def fine_dims(stem: str) -> tuple[float, float, float]:
    """(w, d, h) from the `SPEC = Spec(...)` line of the asset source (no bpy needed)."""
    tree = ast.parse((FINE_DIR / f"{stem}.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "SPEC" for t in node.targets
        ):
            call = node.value
            if isinstance(call, ast.Call):
                w, d, h = ast.literal_eval(call.args[2])
                return (float(w), float(d), float(h))
    raise ValueError(f"no SPEC in {stem}.py")
