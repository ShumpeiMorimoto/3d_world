from your_package.bl.facade_block import BUILDINGS, faces
from your_package.bl.facade_grid import bay_opening_u
from your_package.bl.shop_signs import NAMES, PALETTES, plan_signs


def test_one_sign_per_shop_bay_inside_its_bay() -> None:
    plan = faces(BUILDINGS[0])[0].plan
    signs = plan_signs(plan, 1)
    shops = [i for i, k in enumerate(plan.ground) if k in ("shop", "shop_door")]
    assert len(signs) == len(shops)
    for s, bay in zip(signs, shops, strict=True):
        u0, u1 = bay_opening_u(bay)
        assert u0 <= s.u0 < s.u1 <= u1


def test_neighbouring_signs_differ_in_text_and_colour() -> None:
    signs = plan_signs(faces(BUILDINGS[0])[0].plan, 2)
    assert len({s.text for s in signs}) == len(signs)
    assert len({s.palette for s in signs}) == len(signs)
    assert {s.bold for s in signs} != {0.0}


def test_names_are_generic_and_palettes_valid() -> None:
    assert all(len(n) >= 2 for n in NAMES)
    assert all(0 <= s.palette < len(PALETTES) for s in plan_signs(faces(BUILDINGS[2])[0].plan, 3))


def test_stickers_sit_inside_the_glass_height() -> None:
    for s in plan_signs(faces(BUILDINGS[0])[0].plan, 4):
        assert 0.45 < s.sticker_v < 3.05
