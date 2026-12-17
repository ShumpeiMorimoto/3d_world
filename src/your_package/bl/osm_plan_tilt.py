from dataclasses import replace
from math import atan2, cos, degrees, radians, sin

from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_types import Attach


def tilt_to_ground(a: Attach, ground: Ground) -> Attach:
    """Centre at the mean of the end heights, pitched along the heading; never rolled."""
    r = radians(a.rot_deg)
    h = (cos(r), sin(r)) if a.along_x else (sin(r), -cos(r))
    half = a.span / 2
    zf = ground(a.x + h[0] * half, a.y + h[1] * half)
    zb = ground(a.x - h[0] * half, a.y - h[1] * half)
    pitch = -degrees(atan2(zf - zb, a.span))
    z = a.z + (zf + zb) / 2
    if a.along_x:
        return replace(a, z=z, tilt_y_deg=pitch)
    return replace(a, z=z, tilt_x_deg=pitch)
