from your_package.bl.coded.jungle._stone import ROCKT
from your_package.bl.coded.prim import Kit
from your_package.bl.coded.rock_points import rock_points


def chunk(
    k: Kit,
    seed: int,
    size: tuple[float, float, float],
    at: tuple[float, float, float] = (0.0, 0.0, 0.0),
    n: int = 18,
    lean: tuple[float, float] = (0.0, 0.0),
    trio: tuple[str, str, str] = ROCKT,
) -> None:
    k.hull(rock_points(seed, size, n, lean), *trio, at=at, split=(0.82, 0.1))
