import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from drive import console, look_through, run  # noqa: E402

POSES = os.environ.get("UE_FPS_POSES", "street,walk").split(",")
WARMUP_S = float(os.environ.get("UE_WARMUP_S", "20"))
MEASURE_S = float(os.environ.get("UE_MEASURE_S", "10"))
TAG = os.environ.get("UE_FPS_TAG", "swrt")


def steps():
    yield ("s", 5.0)
    for name in POSES:
        look_through(name)
        yield ("s", WARMUP_S)
        console("CsvProfile Start")
        yield ("s", MEASURE_S)
        console("CsvProfile Stop")
        yield ("s", 2.0)
        unreal_log(f"FPS_POSE {TAG} {name}")


def unreal_log(msg: str) -> None:
    import unreal

    unreal.log(msg)


run(steps)
