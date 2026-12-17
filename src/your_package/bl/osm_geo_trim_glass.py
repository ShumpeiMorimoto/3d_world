import random

from your_package.bl.osm_plan_types import BuildingPlan
from your_package.bl.trim_tint import GLASS_TINTS


def glass_tint(plan: BuildingPlan) -> str:
    return random.Random(plan.seed * 17 + 9).choice(sorted(GLASS_TINTS))
