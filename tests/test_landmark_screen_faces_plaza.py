from math import cos, radians, sin

from tests.street_world import load_world, needs_real

PLAZA = (10.0, -30.0)


@needs_real
def test_screen_giant_faces_the_plaza_head_on() -> None:
    (screen,) = load_world().of("screen_giant")
    r = radians(screen.rot_deg)
    front = (sin(r), -cos(r))
    dx, dy = PLAZA[0] - screen.x, PLAZA[1] - screen.y
    norm = (dx * dx + dy * dy) ** 0.5
    assert (front[0] * dx + front[1] * dy) / norm > 0.9
