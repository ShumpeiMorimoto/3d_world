import math
import random
from dataclasses import dataclass

CHAR_FRONT = -90.0
KINDS = (
    "character-male-a",
    "character-male-b",
    "character-male-c",
    "character-male-d",
    "character-male-e",
    "character-male-f",
    "character-male-g",
    "character-female-a",
    "character-female-b",
    "character-female-c",
    "character-female-d",
    "character-female-e",
    "character-female-f",
)
POSES = {
    "stand": ("idle", 1),
    "idle": ("idle", 20),
    "chat": ("emote-yes", 5),
    "walk_a": ("walk", 5),
    "walk_b": ("walk", 10),
    "carry": ("holding-both", 1),
    "hold": ("holding-right", 1),
    "sit": ("sit", 1),
}
RADIUS = 0.45


@dataclass(frozen=True)
class Person:
    kind: str
    x: float
    y: float
    face_deg: float
    action: str = "static"
    frame: int = 1
    z_off: float = 0.0


def make(
    rng: random.Random, x: float, y: float, face_deg: float, pose: str, z_off: float = 0.0
) -> Person:
    action, frame = POSES[pose]
    return Person(rng.choice(KINDS), x, y, face_deg, action, frame, z_off)


def facing_pair(
    rng: random.Random, x: float, y: float, axis_deg: float, gap: float, poses: tuple[str, str]
) -> list[Person]:
    dx, dy = math.cos(math.radians(axis_deg)) * gap / 2, math.sin(math.radians(axis_deg)) * gap / 2
    return [
        make(rng, x - dx, y - dy, axis_deg, poses[0]),
        make(rng, x + dx, y + dy, axis_deg + 180.0, poses[1]),
    ]
