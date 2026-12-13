import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from drive import console, look_through, run  # noqa: E402
from scene_constants import CAMERAS, OUT_DIR, OUT_PREFIX, RES  # noqa: E402

WARMUP_S = float(os.environ.get("UE_WARMUP_S", "20"))


def steps():
    yield ("s", 5.0)
    for name in os.environ.get("UE_POSES", ",".join(CAMERAS)).split(","):
        look_through(name)
        yield ("s", WARMUP_S)
        out = f"{OUT_DIR}/{OUT_PREFIX}_{name}.png"
        console(f'HighResShot {RES[0]}x{RES[1]} filename="{out}"')
        yield ("s", 3.0)


run(steps)
