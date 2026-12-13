import pytest

from your_package.bl.facade_block import BUILDINGS, LEFT, MAIN, RIGHT, faces
from your_package.bl.facade_grid import eave_z
from your_package.bl.street_plan import FOOT_X, FOOT_Y


def test_main_keeps_original_footprint() -> None:
    assert (MAIN.x0, MAIN.x1) == pytest.approx(FOOT_X)
    assert MAIN.depth == pytest.approx(FOOT_Y[1])


def test_buildings_do_not_overlap_along_the_street() -> None:
    spans = sorted((b.x0, b.x1) for b in BUILDINGS)
    for (_, right), (left, _) in zip(spans, spans[1:], strict=False):
        assert right < left


def test_neighbours_differ_in_height_style_and_cornice() -> None:
    assert len({b.floors for b in BUILDINGS}) == 3
    assert len({b.style.name for b in BUILDINGS}) == 3
    assert all(3 <= b.floors <= 6 for b in BUILDINGS)
    assert {b.cornice for b in BUILDINGS} == {True, False}
    assert eave_z(LEFT.floors) > eave_z(MAIN.floors) > eave_z(RIGHT.floors)


@pytest.mark.parametrize("spec", BUILDINGS)
def test_faces_close_the_footprint(spec) -> None:
    by_name = {f.plan.name: f for f in faces(spec)}
    assert set(by_name) == {"south", "east", "north", "west"}
    assert len(by_name["south"].plan.ground) == spec.bays
    assert len(by_name["east"].plan.ground) == spec.side_bays
    assert len(by_name["west"].plan.ground) == spec.side_bays
    assert all(f.plan.floors == spec.floors for f in by_name.values())
    assert by_name["south"].origin[0] == pytest.approx(spec.x0 + 0.25)
