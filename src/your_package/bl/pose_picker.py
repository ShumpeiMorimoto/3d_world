import math
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from your_package.bl.footprint import Box, distance

EYE = 1.65
MIN_CLEAR = 3.0
CENTRE_FRAC = 0.6
SENSOR_W = 36.0
SENSOR_H = 20.25
GRID_STEP = 0.5
RAY_STEP = 0.25
SUBJECT_MARGIN = 1.5
PERSON_SIZE = 0.7
PERSON_TOP = 1.7
PERSON_LANE = 0.9
PERSON_FRAME_MAX = 0.2
PERSON_BLOCK_MIN = 0.05
BIG_PROP_RADIUS = 3.5

V3 = tuple[float, float, float]


@dataclass(frozen=True)
class Obstacle:
    box: Box
    top: float
    bottom: float = 0.0
    person: bool = False
    crown: bool = False
    thin: bool = False
    prop: bool = False


@dataclass(frozen=True)
class Shot:
    name: str
    subject: V3
    zones: tuple[Box, ...]
    lens_mm: float
    min_dist: float
    max_dist: float
    bearing_deg: float | None = None
    aim: V3 | None = None
    perf: bool = False
    width: float = 0.0
    crown_clear: float = MIN_CLEAR
    thin_range: float = 0.0
    prop_range: float = 0.0
    lift: float = 0.0


@dataclass(frozen=True)
class Scene:
    obstacles: Sequence[Obstacle]
    ground: Callable[[float, float], float]
    no_go: Sequence[Box] = ()


@dataclass(frozen=True)
class Pose:
    name: str
    location: V3
    target: V3
    lens_mm: float
    perf: bool = False

    @property
    def hfov_deg(self) -> float:
        return math.degrees(2 * math.atan(SENSOR_W / 2 / self.lens_mm))


class PoseError(Exception):
    pass


def person_obstacle(x: float, y: float) -> Obstacle:
    return Obstacle(Box(x, y, 0.0, PERSON_SIZE, PERSON_SIZE), PERSON_TOP, person=True)


def inside(x: float, y: float, box: Box) -> bool:
    return distance(x, y, box) < 0.0


def clearance(
    x: float, y: float, obstacles: Sequence[Obstacle], crown_clear: float = MIN_CLEAR
) -> float:
    extra = crown_clear - MIN_CLEAR
    return min(
        (distance(x, y, o.box) - (extra if o.crown else 0.0) for o in obstacles), default=math.inf
    )


def on_ground(x: float, y: float, shot: Shot, scene: Scene) -> bool:
    if not any(inside(x, y, z) for z in shot.zones):
        return False
    if any(inside(x, y, b) for b in scene.no_go):
        return False
    return not any(inside(x, y, o.box) for o in scene.obstacles)


def _near_ray(cam: V3, sx: float, sy: float, o: Obstacle) -> bool:
    if o.person:
        return True
    dx, dy = sx - cam[0], sy - cam[1]
    ln = max(dx * dx + dy * dy, 1e-9)
    t = max(0.0, min(1.0, ((o.box.x - cam[0]) * dx + (o.box.y - cam[1]) * dy) / ln))
    reach = math.hypot(o.box.w, o.box.d) / 2 + 0.01
    return math.hypot(o.box.x - cam[0] - t * dx, o.box.y - cam[1] - t * dy) <= reach


def view_blocked(cam: V3, shot: Shot, scene: Scene) -> Obstacle | None:
    sx, sy, sz = shot.subject
    span = math.hypot(sx - cam[0], sy - cam[1])
    live = [
        o
        for o in scene.obstacles
        if distance(sx, sy, o.box) >= SUBJECT_MARGIN and _near_ray(cam, sx, sy, o)
    ]
    steps = max(1, int(span / RAY_STEP))
    for i in range(1, steps):
        t = i / steps
        x, y, z = cam[0] + (sx - cam[0]) * t, cam[1] + (sy - cam[1]) * t, cam[2] + (sz - cam[2]) * t
        for o in live:
            if o.person:
                near = person_height_frac(
                    math.hypot(o.box.x - cam[0], o.box.y - cam[1]), shot.lens_mm
                )
                if (
                    near >= PERSON_BLOCK_MIN
                    and distance(x, y, o.box) < PERSON_LANE + shot.width / 2
                ):
                    return o
            elif o.bottom <= z <= o.top and inside(x, y, o.box):
                return o
    return None


def person_height_frac(dist: float, lens_mm: float) -> float:
    return PERSON_TOP / max(dist, 0.1) * lens_mm / SENSOR_H


def subject_off_centre(cam: V3, shot: Shot) -> bool:
    aim = shot.aim or shot.subject
    sx, sy, sz = shot.subject
    ax, ay, az = aim
    yaw = math.atan2(-(ax - cam[0]), ay - cam[1]) - math.atan2(-(sx - cam[0]), sy - cam[1])
    yaw = (yaw + math.pi) % (2 * math.pi) - math.pi
    pitch_a = math.atan2(az - cam[2], math.hypot(ax - cam[0], ay - cam[1]))
    pitch_s = math.atan2(sz - cam[2], math.hypot(sx - cam[0], sy - cam[1]))
    half_h = math.atan(SENSOR_W / 2 / shot.lens_mm) * CENTRE_FRAC
    half_v = math.atan(SENSOR_H / 2 / shot.lens_mm) * CENTRE_FRAC
    return abs(yaw) > half_h or abs(pitch_a - pitch_s) > half_v


def person_in_frame(cam: V3, shot: Shot, scene: Scene) -> bool:
    ax, ay, _ = shot.aim or shot.subject
    heading = math.atan2(ay - cam[1], ax - cam[0])
    half = math.atan(SENSOR_W / 2 / shot.lens_mm) * 1.1
    for o in scene.obstacles:
        if not o.person or distance(shot.subject[0], shot.subject[1], o.box) < SUBJECT_MARGIN:
            continue
        dx, dy = o.box.x - cam[0], o.box.y - cam[1]
        off = (math.atan2(dy, dx) - heading + math.pi) % (2 * math.pi) - math.pi
        frac = person_height_frac(math.hypot(dx, dy), shot.lens_mm)
        if frac > PERSON_FRAME_MAX and abs(off) < half:
            return True
    return False


def thin_in_view(cam: V3, shot: Shot, scene: Scene) -> bool:
    ax, ay, _ = shot.aim or shot.subject
    heading = math.atan2(ay - cam[1], ax - cam[0])
    half = math.atan(SENSOR_W / 2 / shot.lens_mm) * CENTRE_FRAC
    for o in scene.obstacles:
        if not o.thin or o.top <= cam[2]:
            continue
        dx, dy = o.box.x - cam[0], o.box.y - cam[1]
        off = (math.atan2(dy, dx) - heading + math.pi) % (2 * math.pi) - math.pi
        if math.hypot(dx, dy) <= shot.thin_range and abs(off) < half:
            return True
    return False


def prop_in_view(cam: V3, shot: Shot, scene: Scene) -> bool:
    ax, ay, _ = shot.aim or shot.subject
    heading = math.atan2(ay - cam[1], ax - cam[0])
    half = math.atan(SENSOR_W / 2 / shot.lens_mm)
    for o in scene.obstacles:
        if not o.prop:
            continue
        dx, dy = o.box.x - cam[0], o.box.y - cam[1]
        off = (math.atan2(dy, dx) - heading + math.pi) % (2 * math.pi) - math.pi
        gap = distance(cam[0], cam[1], o.box)
        radius = math.hypot(o.box.w, o.box.d) / 2
        if gap > shot.prop_range * (2.0 if radius >= BIG_PROP_RADIUS else 1.0):
            continue
        slack = math.asin(min(1.0, radius / max(math.hypot(dx, dy), radius)))
        if abs(off) < half + slack:
            return True
    return False


def reject_reason(x: float, y: float, shot: Shot, scene: Scene) -> str | None:
    if not on_ground(x, y, shot, scene):
        return "not on a walkable zone (or inside a building/river)"
    if clearance(x, y, scene.obstacles, shot.crown_clear) < MIN_CLEAR:
        return f"obstacle or person within {MIN_CLEAR:g} m"
    cam = (x, y, scene.ground(x, y) + EYE + shot.lift)
    if person_in_frame(cam, shot, scene):
        return f"person taller than {PERSON_FRAME_MAX:.0%} of the frame"
    if shot.thin_range and thin_in_view(cam, shot, scene):
        return f"thin post or small prop within {shot.thin_range:g} m in the central frame"
    if shot.prop_range and prop_in_view(cam, shot, scene):
        return f"foreground prop within {shot.prop_range:g} m in the frame"
    if view_blocked(cam, shot, scene) is not None:
        return "view to the subject is blocked"
    if subject_off_centre(cam, shot):
        return "subject outside the central frame"
    return None


def _score(x: float, y: float, shot: Shot) -> float:
    sx, sy, _ = shot.subject
    d = math.hypot(x - sx, y - sy)
    score = abs(d - (shot.min_dist + shot.max_dist) / 2)
    if shot.bearing_deg is not None:
        want = math.radians(shot.bearing_deg)
        dev = math.atan2(y - sy, x - sx) - want
        score += abs((dev + math.pi) % (2 * math.pi) - math.pi) * d
    return score


def _grid(zone: Box) -> list[tuple[float, float]]:
    r = math.hypot(zone.w, zone.d) / 2
    n = int(r / GRID_STEP)
    return [
        (round(zone.x + i * GRID_STEP, 3), round(zone.y + j * GRID_STEP, 3))
        for i in range(-n, n + 1)
        for j in range(-n, n + 1)
    ]


def pick(shot: Shot, scene: Scene) -> Pose:
    sx, sy, sz = shot.subject
    passed: list[tuple[float, float, float]] = []
    reasons: Counter[str] = Counter()
    seen: set[tuple[float, float]] = set()
    for zone in shot.zones:
        for x, y in _grid(zone):
            if (x, y) in seen or not shot.min_dist <= math.hypot(x - sx, y - sy) <= shot.max_dist:
                continue
            seen.add((x, y))
            why = reject_reason(x, y, shot, scene)
            if why is None:
                passed.append((_score(x, y, shot), x, y))
            else:
                reasons[why] += 1
    if not passed:
        detail = ", ".join(f"{n} x {why}" for why, n in reasons.most_common()) or "no candidates"
        raise PoseError(f"{shot.name}: no valid camera position ({detail})")
    _, x, y = min(passed)
    return Pose(
        shot.name,
        (x, y, round(scene.ground(x, y) + EYE + shot.lift, 2)),
        shot.aim or shot.subject,
        shot.lens_mm,
        shot.perf,
    )


def poses_document(poses: Sequence[Pose]) -> dict[str, object]:
    return {
        "coords": "blender (Z up, metres, right-handed)",
        "sensor_width_mm": SENSOR_W,
        "poses": [
            {
                "name": p.name,
                "location": list(p.location),
                "target": list(p.target),
                "lens_mm": p.lens_mm,
                "hfov_deg": round(p.hfov_deg, 2),
                **({"perf": True} if p.perf else {}),
            }
            for p in poses
        ],
    }
