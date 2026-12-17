from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points

LIGHT, MID, DARK = "ochre", "stone", "rock_dk"


def chunk(
    k: Kit,
    seed: int,
    size: tuple[float, float, float],
    at: tuple[float, float, float] = (0.0, 0.0, 0.0),
    n: int = 16,
    lean: tuple[float, float] = (0.0, 0.0),
    rz: float = 0.0,
) -> None:
    k.hull(rock_points(seed, size, n, lean), LIGHT, MID, DARK, at=at, rz=rz, split=(0.62, 0.1))
