from math import hypot

import pytest

from tests.plaza_world import arch_axis
from tests.street_world import World, load_world, needs_real
from your_package.bl.osm_plan_arch import ARCH, STREET_NAME

pytestmark = needs_real


@pytest.fixture(scope="module")
def world() -> World:
    return load_world()


def test_arch_spans_the_shopping_street_between_buildings(world: World) -> None:
    arches = world.of(ARCH)
    assert len(arches) == 1
    a = arches[0]
    assert 10.0 <= hypot(a.x, a.y) <= 20.0
    ids = {r.osm_id for r in world.data.roads if r.name == STREET_NAME}
    best = min(
        (
            (
                abs((b[0] - s[0]) * (a.y - s[1]) - (b[1] - s[1]) * (a.x - s[0]))
                / hypot(b[0] - s[0], b[1] - s[1])
            )
            for r in world.plan.roads
            if r.osm_id in ids
            for s, b in zip(r.points, r.points[1:], strict=False)
        ),
        default=99.0,
    )
    assert best < 1.0
    ax, ay = arch_axis(a)
    for k in (-4.7, -4.0, 4.0, 4.7):
        assert not world.in_building((a.x + ay * k * -1, a.y + ax * k))
