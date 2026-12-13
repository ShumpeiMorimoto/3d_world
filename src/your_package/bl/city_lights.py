from your_package.bl import lights
from your_package.bl.sign_layout import OUTWARD, PALETTE, SignSpec
from your_package.bl.street_props import LampHead

LAMP_COLOR = (1.0, 0.72, 0.42)
LAMP_WATTS = 350.0
MAX_LIGHTS = 60


def add_lights(signs: list[SignSpec], heads: list[LampHead], lamp_budget: int) -> int:
    n = 0
    for i, h in enumerate(sorted(heads, key=lambda h: h.x**2 + h.y**2)[:lamp_budget]):
        lights.add_point(f"LampLight_{i:02d}", (h.x, h.y, h.z - 0.3), LAMP_WATTS, LAMP_COLOR, 0.25)
        n += 1
    for i, s in enumerate(signs):
        if not s.light:
            continue
        ox, oy = OUTWARD[s.side]
        dist = (s.width if s.kind == "blade" else 0.0) + 2.5
        if s.side in ("W", "E"):
            pos = (s.wall + ox * dist, s.along, (s.z0 + s.z1) / 2)
        else:
            pos = (s.along, s.wall + oy * dist, (s.z0 + s.z1) / 2)
        watts = 250.0 + 40.0 * s.width
        lights.add_point(f"SignLight_{i:02d}", pos, watts, PALETTE[s.color], 0.6)
        n += 1
    assert n <= MAX_LIGHTS
    return n
