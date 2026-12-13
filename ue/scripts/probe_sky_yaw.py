import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unreal  # noqa: E402
from drive import console, look_through, pose_camera, run  # noqa: E402
from scene_constants import OUT_DIR, RES  # noqa: E402


def steps():
    yield ("s", 4.0)
    cam = pose_camera("sun")
    cam.get_cine_camera_component().set_editor_property("current_focal_length", 12.0)
    for k in range(4):
        cam.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=53.0, yaw=90.0 * k), False)
        look_through("sun")
        yield ("s", 6.0)
        console(f'HighResShot {RES[0]}x{RES[1]} filename="{OUT_DIR}/skyyaw_{k}.png"')
        yield ("s", 2.0)


run(steps)
