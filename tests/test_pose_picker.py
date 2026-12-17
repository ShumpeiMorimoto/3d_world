import pytest

from your_package.bl.footprint import Box
from your_package.bl.pose_picker import (
    Obstacle,
    PoseError,
    Scene,
    Shot,
    person_obstacle,
    pick,
    reject_reason,
)

ROAD = Box(0.0, 0.0, 0.0, 60.0, 4.0)
SHOT = Shot("s", (25.0, 0.0, 2.0), (ROAD,), 26, 10, 50, bearing_deg=180)


def flat(*obstacles: Obstacle, no_go: tuple[Box, ...] = ()) -> Scene:
    return Scene(obstacles, lambda x, y: 0.0, no_go)


def test_person_in_front_of_camera_is_rejected() -> None:
    scene = flat(person_obstacle(-18.0, 0.0))
    assert "within" in (reject_reason(-20.0, 0.0, SHOT, scene) or "")
    assert reject_reason(-20.0, 0.0, SHOT, flat()) is None


def test_blocked_line_of_sight_is_rejected() -> None:
    wall = Obstacle(Box(0.0, 0.0, 0.0, 0.5, 4.0), 3.0)
    assert reject_reason(-20.0, 0.0, SHOT, flat(wall)) == "view to the subject is blocked"


def test_camera_in_river_is_rejected() -> None:
    river = Box(-20.0, 0.0, 0.0, 6.0, 10.0)
    assert "not on a walkable" in (reject_reason(-20.0, 0.0, SHOT, flat(no_go=(river,))) or "")


def test_subject_outside_central_frame_is_rejected() -> None:
    shot = Shot("s", (25.0, 0.0, 2.0), (ROAD,), 26, 10, 50, aim=(25.0, 40.0, 2.0))
    assert reject_reason(-20.0, 0.0, shot, flat()) == "subject outside the central frame"


def test_pick_avoids_person_and_fails_with_reason_when_nothing_fits() -> None:
    pose = pick(SHOT, flat(person_obstacle(-24.0, 0.0)))
    assert abs(pose.location[0] - (-24.0)) >= 3.0 or abs(pose.location[1]) >= 3.0
    wall = Obstacle(Box(18.0, 0.0, 0.0, 0.5, 4.0), 3.0)
    with pytest.raises(PoseError, match="blocked"):
        pick(SHOT, flat(wall))


def test_person_near_the_edge_of_the_frame_is_rejected() -> None:
    scene = flat(person_obstacle(-12.0, 3.0))
    assert "of the frame" in (reject_reason(-20.0, 0.0, SHOT, scene) or "")
    assert reject_reason(-20.0, 0.0, SHOT, flat(person_obstacle(-26.0, 3.5))) is None


def test_person_beside_the_sight_line_far_away_blocks_it() -> None:
    assert reject_reason(-20.0, 0.0, SHOT, flat(person_obstacle(5.0, 0.6))) == (
        "view to the subject is blocked"
    )


def test_thin_post_in_the_central_frame_is_rejected_only_when_the_rule_is_on() -> None:
    post = Obstacle(Box(-14.0, 0.2, 0.0, 0.3, 0.3), 5.0, thin=True)
    on = Shot("s", (25.0, 0.0, 2.0), (ROAD,), 26, 10, 50, thin_range=8.0)
    assert "thin post" in (reject_reason(-20.0, 0.0, on, flat(post)) or "")
    assert reject_reason(-20.0, 0.0, SHOT, flat(post)) is None
    far = Obstacle(Box(-5.0, 0.2, 0.0, 0.3, 0.3), 5.0, thin=True)
    assert reject_reason(-20.0, 0.0, on, flat(far)) is None
    side = Obstacle(Box(-14.0, 3.9, 0.0, 0.3, 0.3), 5.0, thin=True)
    assert reject_reason(-20.0, 0.0, on, flat(side)) is None


def test_foreground_prop_in_frame_is_rejected_only_when_the_rule_is_on() -> None:
    rock = Obstacle(Box(-14.0, 3.5, 0.0, 2.0, 2.0), 2.0, prop=True)
    on = Shot("s", (25.0, 0.0, 2.0), (ROAD,), 26, 10, 50, prop_range=8.0)
    assert "foreground prop" in (reject_reason(-20.0, 0.0, on, flat(rock)) or "")
    assert reject_reason(-20.0, 0.0, SHOT, flat(rock)) is None
    far = Obstacle(Box(-2.0, 3.5, 0.0, 2.0, 2.0), 2.0, prop=True)
    assert reject_reason(-20.0, 0.0, on, flat(far)) is None
    side = Obstacle(Box(-14.0, 20.0, 0.0, 2.0, 2.0), 2.0, prop=True)
    assert reject_reason(-20.0, 0.0, on, flat(side)) is None
