from dataclasses import dataclass, field

from your_package.bl.footprint import Box
from your_package.bl.person import Person
from your_package.bl.wafuu_court import court_props
from your_package.bl.wafuu_dress import dress_street
from your_package.bl.wafuu_forest import forest
from your_package.bl.wafuu_people import plan_people
from your_package.bl.wafuu_precinct import precinct_items
from your_package.bl.wafuu_street import street_rows
from your_package.bl.wafuu_types import BUILDINGS, Item

BRIDGE = Item("taikobashi", 24.0, 0.0, 0.0)
SEED = 7


@dataclass
class Plan:
    items: list[Item] = field(default_factory=list)
    people: list[Person] = field(default_factory=list)

    @property
    def buildings(self) -> list[Item]:
        return [i for i in self.items if i.name in BUILDINGS]

    @property
    def path_zones(self) -> list[Box]:
        return [
            Box(-16.0, 0.0, 0.0, 70.0, 4.4),
            Box(55.0, 0.0, 0.0, 26.0, 4.4),
            Box(24.0, 0.0, 0.0, 7.0, 300.0),
        ]


def plan_wafuu_town(seed: int = SEED) -> Plan:
    base = street_rows(seed) + precinct_items() + [BRIDGE]
    houses = [i for i in base if i.name in BUILDINGS]
    dressing = dress_street(seed, houses, [i for i in base if i.name not in BUILDINGS])
    items = base + dressing
    items += court_props(seed, items)
    items += forest(seed, items)
    return Plan(items, plan_people(seed, items))
