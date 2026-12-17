from collections import Counter
from collections.abc import Iterable

from your_package.bl.osm_plan_fine import SEDANS, fine_ref, swapped
from your_package.bl.osm_plan_types import Attach

TRIS: dict[str, int] = {
    swapped("taxi_sedan"): 6658,
    **{fine_ref(n): 6566 for n in SEDANS},
    swapped("car_kei"): 6460,
    swapped("car_van"): 6868,
    swapped("truck_small"): 6462,
    swapped("bus_city"): 10900,
    swapped("signal_car"): 700,
    swapped("signal_ped"): 508,
    swapped("street_lamp"): 576,
    swapped("guard_rail"): 560,
    swapped("street_tree_a"): 1238,
    swapped("street_tree_b"): 1200,
    fine_ref("street_tree_wide"): 2200,
}
CAR_NAMES = (
    swapped("taxi_sedan"),
    *(fine_ref(n) for n in SEDANS),
    swapped("car_kei"),
    swapped("car_van"),
    swapped("truck_small"),
    swapped("bus_city"),
)
RAIL_MAX = 110
TREE_TOTAL = 61


def kind_counts(attachments: Iterable[Attach]) -> Counter[str]:
    return Counter(a.name for a in attachments if a.name in TRIS)


def triangles(attachments: Iterable[Attach]) -> int:
    return sum(TRIS[a.name] for a in attachments if a.name in TRIS)
