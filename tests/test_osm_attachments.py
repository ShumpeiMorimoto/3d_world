from math import cos, hypot, radians, sin
from pathlib import Path

import pytest

from your_package.bl.osm_load import load_osm
from your_package.bl.osm_plan import plan_osm
from your_package.bl.osm_plan_assets import BILLBOARDS, BLADES, DIMS
from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_geom import point_in_polygon
from your_package.bl.osm_plan_landmarks import LANDMARKS
from your_package.bl.osm_plan_mounts import edge_clearance, sample_points
from your_package.bl.osm_plan_style import roof_z
from your_package.bl.osm_plan_types import Attach, OsmPlan
from your_package.osm.types import OsmData

REAL = Path(__file__).resolve().parents[1] / ".cache" / "osm" / "shibuya.json"
pytestmark = pytest.mark.skipif(not REAL.exists(), reason="no .cache/osm/shibuya.json")


@pytest.fixture(scope="module")
def world() -> tuple[OsmData, OsmPlan]:
    data = load_osm("shibuya")
    return data, plan_osm(data)


def _front(a: Attach) -> tuple[float, float]:
    r = radians(a.rot_deg)
    return sin(r), -cos(r)


def _inside_any(pts, plan: OsmPlan) -> bool:
    return any(point_in_polygon(p, b.outline) for b in plan.buildings if b.drawn for p in pts)


def _pts(a: Attach):
    w, d, _ = DIMS[a.name]
    return sample_points(a.x, a.y, _front(a), w * a.scale, d * a.scale)


def test_every_landmark_name_hits_exactly_one_real_building(world) -> None:
    data, plan = world
    for name in LANDMARKS:
        hits = [b for b in data.buildings if b.name == name]
        assert len(hits) == 1, name
        assert next(p for p in plan.buildings if p.osm_id == hits[0].osm_id).landmark


def test_wall_mounted_signs_are_not_buried_floating_or_over_the_road(world) -> None:
    _, plan = world
    walls = [a for a in plan.attachments if a.name in BLADES or a.name.startswith("screen_")]
    assert len(walls) > 100
    for a in walls:
        assert not _inside_any(_pts(a), plan), a
        w, d, h = DIMS[a.name]
        owner = None
        tol = 1.7 if a.name == "screen_giant" else 0.05
        nx, ny = _front(a)
        wall = (a.x - nx * (d * a.scale / 2 + 0.16), a.y - ny * (d * a.scale / 2 + 0.16))
        for b in plan.buildings:
            if b.drawn and edge_clearance(wall, b.outline) < tol:
                owner = b
        assert owner is not None, a
        assert a.z + h * a.scale <= owner.height + 1e-6, a
        assert d * a.scale <= 1.5


def test_blades_stay_within_reach_and_do_not_overlap(world) -> None:
    _, plan = world
    blades = [a for a in plan.attachments if a.name in BLADES]
    assert all(hypot(a.x, a.y) <= 250.0 for a in blades)
    for i, a in enumerate(blades):
        for b in blades[i + 1 :]:
            if hypot(a.x - b.x, a.y - b.y) < 1.0:
                za, zb = DIMS[a.name][2], DIMS[b.name][2]
                assert a.z + za <= b.z or b.z + zb <= a.z


def test_roof_things_fit_on_the_roof(world) -> None:
    _, plan = world
    roofed = [a for a in plan.attachments if a.name in BILLBOARDS or a.name.startswith("roof_")]
    assert len(roofed) > 30
    for a in roofed:
        owners = [
            p
            for p in plan.buildings
            if p.drawn
            and round(roof_z(p.height), 3) == round(a.z, 3)
            and all(point_in_polygon(q, p.outline) for q in _pts(a))
        ]
        assert owners, a
        if a.name in BILLBOARDS:
            assert 15.0 <= owners[0].height <= 60.0


def test_landmark_attachments_exist_and_are_sized(world) -> None:
    _, plan = world
    names = {a.name for a in plan.attachments}
    assert {
        "screen_giant",
        "cylinder_tower",
        "corner_drum",
        "sky_crown",
        swapped("station_canopy"),
    } <= names
    tower = next(a for a in plan.attachments if a.name == "cylinder_tower")
    b109 = next(b for b in plan.buildings if b.name == "Shibuya 109")
    assert DIMS["cylinder_tower"][2] > b109.height
    crown = next(a for a in plan.attachments if a.name == "sky_crown")
    sq = next(b for b in plan.buildings if b.name == "渋谷スクランブルスクエア")
    assert all(point_in_polygon(p, sq.outline) for p in _pts(crown))
    assert point_in_polygon((tower.x, tower.y), b109.outline)


def test_screens_face_the_crossing(world) -> None:
    _, plan = world
    for a in plan.attachments:
        if a.name in ("screen_wide", "screen_tall"):
            nx, ny = _front(a)
            assert (nx * -a.x + ny * -a.y) / hypot(a.x, a.y) >= 0.5, a
            assert hypot(a.x, a.y) <= 95.0
