from collections import Counter
from collections.abc import Iterable

from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_types import Attach

PROP_NAMES = frozenset(
    {
        "dog_statue",
        swapped("police_box"),
        swapped("subway_entrance"),
        swapped("planter_ring"),
        swapped("bench_plaza"),
        swapped("info_board"),
        swapped("bollard"),
        swapped("street_arch"),
        swapped("vending_a"),
        swapped("vending_b"),
        swapped("utility_box"),
        swapped("bike_rack"),
    }
)


def prop_counts(attachments: Iterable[Attach]) -> Counter[str]:
    return Counter(a.name for a in attachments if a.name in PROP_NAMES)
