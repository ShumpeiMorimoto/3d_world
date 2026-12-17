from your_package.bl.osm_plan_fine import FINE_USED, fine_dims, fine_ref, swapped

DIMS: dict[str, tuple[float, float, float]] = {
    "sign_blade_a": (0.42, 1.0, 8.0),
    "sign_blade_b": (0.42, 1.4, 12.0),
    "sign_blade_c": (0.42, 1.2, 6.0),
    "screen_wide": (16.0, 0.5, 9.0),
    "screen_tall": (7.0, 0.5, 14.0),
    "screen_giant": (19.0, 0.7, 23.0),
    "cylinder_tower": (15.0, 15.0, 48.0),
    "corner_drum": (11.9, 11.9, 30.0),
    "sky_crown": (40.0, 40.0, 12.0),
    "dog_statue": (1.7, 2.1, 3.25),
}
DIMS.update({fine_ref(n): fine_dims(n) for n in FINE_USED})
BLADES = ("sign_blade_a", "sign_blade_b", "sign_blade_c")
BILLBOARDS = tuple(swapped(f"billboard_roof_{k}") for k in "abc")
