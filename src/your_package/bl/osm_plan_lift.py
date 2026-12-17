from dataclasses import replace

from your_package.bl.osm_ground import Ground
from your_package.bl.osm_plan_tilt import tilt_to_ground
from your_package.bl.osm_plan_types import Attach


def lift_attachments(
    items: tuple[Attach, ...], floors: dict[int, float], ground: Ground
) -> tuple[Attach, ...]:
    if ground.flat:
        return items
    out = []
    for a in items:
        if a.fixed:
            out.append(a)
        elif a.anchor is not None:
            out.append(replace(a, z=a.z + floors.get(a.anchor, 0.0)))
        elif a.span > 0:
            out.append(tilt_to_ground(a, ground))
        else:
            out.append(replace(a, z=a.z + ground(a.x, a.y)))
    return tuple(out)
