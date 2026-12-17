from dataclasses import dataclass, field

from your_package.bl import neocity_blocks, neocity_people, neocity_props, neocity_traffic
from your_package.bl.neocity_types import BUILDINGS, Item
from your_package.bl.person import Person

SEED = 5


@dataclass
class Plan:
    items: list[Item] = field(default_factory=list)
    people: list[Person] = field(default_factory=list)

    @property
    def buildings(self) -> list[Item]:
        return [i for i in self.items if i.name in BUILDINGS]


def plan_neocity(seed: int = SEED) -> Plan:
    buildings = neocity_blocks.plan_buildings(seed)
    items = buildings + neocity_blocks.structures() + neocity_props.track()
    items += neocity_props.median() + neocity_props.plaza()
    items += neocity_props.lamps_and_trees(items)
    items += neocity_props.frontage(seed, buildings, items)
    items += neocity_props.roofs(buildings)
    items += neocity_traffic.plan_traffic(seed, items)
    items += neocity_props.drones(seed)
    return Plan(items, neocity_people.plan_people(seed, items))
