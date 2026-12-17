import pytest

from your_package.bl.coded.rock_points import rock_points

SIZE = (4.0, 3.0, 2.0)


def test_same_seed_same_points() -> None:
    assert rock_points(7, SIZE) == rock_points(7, SIZE)
    assert rock_points(7, SIZE) != rock_points(8, SIZE)


def test_flat_base_and_bbox_matches_size() -> None:
    pts = rock_points(3, SIZE, n=20, lean=(0.3, -0.2))
    xs, ys, zs = zip(*pts, strict=True)
    assert min(zs) == 0.0
    assert max(zs) == pytest.approx(SIZE[2])
    assert (min(xs), max(xs)) == pytest.approx((-SIZE[0] / 2, SIZE[0] / 2))
    assert (min(ys), max(ys)) == pytest.approx((-SIZE[1] / 2, SIZE[1] / 2))
