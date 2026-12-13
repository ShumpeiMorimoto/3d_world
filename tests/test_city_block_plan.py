import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ue"))

from city_block import plan_ground  # noqa: E402  # ty: ignore[unresolved-import]
from city_block.geom import SW_END, rects_overlap  # noqa: E402  # ty: ignore[unresolved-import]


def test_sidewalk_quadrant_tiles_do_not_overlap() -> None:
    tiles = plan_ground.sidewalk_quadrant(random.Random(1))
    rects = [t.footprint for t in tiles if t.footprint]
    assert len(rects) == len(tiles) > 20
    for i, a in enumerate(rects):
        for b in rects[i + 1 :]:
            assert not rects_overlap(a, b)


def test_sidewalk_reaches_arm_end() -> None:
    tiles = plan_ground.sidewalk_quadrant(random.Random(2))
    ends = [max(t.footprint[2], t.footprint[3]) for t in tiles if t.footprint]
    assert abs(max(ends) - SW_END) < 80
