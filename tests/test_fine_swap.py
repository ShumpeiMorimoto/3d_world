import hashlib
import random
from pathlib import Path

import pytest

from tests.street_world import load_world, needs_real
from your_package.bl.coded.discover import HERE
from your_package.bl.osm_plan_assets import DIMS
from your_package.bl.osm_plan_fine import (
    FINE_USED,
    SWAP,
    TREES,
    fine_dims,
    fine_ref,
    is_fine,
)
from your_package.bl.osm_plan_index import PolygonIndex
from your_package.bl.osm_plan_lanes import StreetCtx, build_ctx
from your_package.bl.osm_plan_signals import ARM_REACH_M
from your_package.bl.osm_plan_trees import crown_clear, crown_r, pick_kind
from your_package.bl.osm_plan_types import RoadPlan
from your_package.bl.osm_plan_viaduct_trains import train_length

CACHE = Path(__file__).resolve().parents[1] / ".cache" / "assets" / "coded"


def _stems(theme: str) -> set[str]:
    return {p.stem for p in (HERE / theme).glob("*.py") if not p.stem.startswith("_")}


def test_swap_table_names_exist_in_the_themes() -> None:
    assert set(SWAP) <= _stems("shibuya") | {"truck_small"}
    assert set(FINE_USED) <= _stems("fine")
    assert {k for k in DIMS if not is_fine(k)} <= _stems("shibuya")


def test_replaced_names_are_not_dimensioned_twice() -> None:
    assert not {k for k in SWAP if k != "truck_small"} & set(DIMS)
    assert "truck_small" not in DIMS
    assert all(fine_ref(n) in DIMS for n in FINE_USED)


def test_fine_dims_come_from_the_spec_and_match_the_built_glb() -> None:
    results = CACHE / "fine" / "results.json"
    if not results.exists():
        pytest.skip("no fine results")
    import json

    for r in json.loads(results.read_text(encoding="utf-8")):
        if r["name"] in FINE_USED:
            for got, want in zip(fine_dims(r["name"]), r["size"], strict=True):
                assert abs(got - want) <= 0.3, r["name"]


def test_every_theme_shares_one_colormap() -> None:
    maps = [p for p in CACHE.glob("*/colormap.png")]
    if len(maps) < 2:
        pytest.skip("no built themes")
    assert len({hashlib.md5(p.read_bytes()).hexdigest() for p in maps}) == 1


def _ctx(road_y: float | None, wall_y: float | None) -> StreetCtx:
    roads = (
        (RoadPlan(1, ((-50.0, road_y), (50.0, road_y)), 6.0, "car", "primary"),)
        if road_y is not None
        else ()
    )
    polys = (
        PolygonIndex(
            [(1, ((-50.0, wall_y), (50.0, wall_y), (50.0, wall_y + 20), (-50.0, wall_y + 20)))]
        )
        if wall_y is not None
        else PolygonIndex([])
    )
    return build_ctx(roads, (), polys, {}, (0.0, 0.0), (), [])


def _kinds(ctx: StreetCtx, p: tuple[float, float]) -> set[str | None]:
    return {pick_kind(ctx, random.Random(k), p) for k in range(20)}


def test_tree_kind_follows_the_free_width() -> None:
    wide, mid, small = (
        fine_ref(n) for n in ("street_tree_wide", "street_tree", "street_tree_small")
    )
    assert _kinds(_ctx(None, None), (0.0, 0.0)) == {wide, mid}
    assert _kinds(_ctx(0.0, 6.6), (0.0, 4.8)) == {small}
    assert _kinds(_ctx(0.0, 4.5), (0.0, 3.75)) == {None}
    assert _kinds(_ctx(0.0, 9.5), (0.0, 6.25)) == {mid}


@needs_real
def test_trees_do_not_overhang_roads_or_buildings() -> None:
    w = load_world()
    names = {fine_ref(n) for n in TREES}
    trees = [a for a in w.plan.attachments if a.name in names]
    assert len(trees) >= 30
    ctx = build_ctx(w.plan.roads, (), w.polys, {}, (0.0, 0.0), (), [])
    for a in trees:
        assert crown_clear(ctx, (a.x, a.y), crown_r(a.name)), (a.name, round(a.x), round(a.y))
    assert {a.name for a in trees} == names


STREET_SWAPS = (
    "signal_car",
    "signal_ped",
    "guard_rail",
    "bollard",
    "vending_a",
    "vending_b",
    "utility_box",
    "info_board",
    "planter_ring",
    "train_green",
    "train_green_cab",
    "train_yellow",
)


@needs_real
def test_street_props_and_trains_are_placed_as_fine_assets_only() -> None:
    w = load_world()
    placed = {a.name for a in w.plan.attachments}
    assert not placed & set(STREET_SWAPS)
    assert {fine_ref(SWAP[k]) for k in STREET_SWAPS} <= placed


def test_street_swaps_use_fine_dims_not_the_old_table() -> None:
    for old in STREET_SWAPS:
        assert old not in DIMS
        assert DIMS[fine_ref(SWAP[old])] == fine_dims(SWAP[old])


def test_signal_arm_reach_follows_the_fine_arm_width() -> None:
    assert DIMS[fine_ref("traffic_signal")][0] - 0.6 == ARM_REACH_M


def test_train_length_uses_the_fine_car_lengths() -> None:
    names = [fine_ref("train_green_cab"), fine_ref("train_green"), fine_ref("train_green_cab")]
    cabs = fine_dims("train_green_cab")[1]
    assert train_length(names) == pytest.approx(2 * cabs + fine_dims("train_green")[1] + 2 * 0.5)


STRUCT_SWAPS = (
    "subway_entrance",
    "police_box",
    "street_arch",
    "bike_rack",
    "station_canopy",
    "catenary_mast",
    "billboard_roof_a",
    "billboard_roof_b",
    "billboard_roof_c",
    "roof_tank",
    "roof_unit",
)
KEPT_STANDARD = ("screen_giant", "screen_wide", "screen_tall", "dog_statue", "cylinder_tower")


@needs_real
def test_structures_are_placed_as_fine_assets_only() -> None:
    w = load_world()
    placed = {a.name for a in w.plan.attachments}
    assert not placed & set(STRUCT_SWAPS)
    assert {fine_ref(SWAP[k]) for k in STRUCT_SWAPS} <= placed
    assert set(KEPT_STANDARD) <= placed


def test_structure_swaps_use_fine_dims_not_the_old_table() -> None:
    for old in STRUCT_SWAPS:
        assert old not in DIMS
        assert DIMS[fine_ref(SWAP[old])] == fine_dims(SWAP[old])
    assert not any(is_fine(k) for k in KEPT_STANDARD)
    assert all(k in DIMS for k in KEPT_STANDARD)


def test_billboard_pool_and_canopy_mount_name_the_fine_assets() -> None:
    from your_package.bl.osm_plan_assets import BILLBOARDS
    from your_package.bl.osm_plan_landmarks import LANDMARKS

    assert tuple(fine_ref(f"billboard_frame_{k}") for k in "abc") == BILLBOARDS
    mounts = {m.asset for lm in LANDMARKS.values() for m in lm.mounts}
    assert fine_ref("station_canopy") in mounts
    assert "station_canopy" not in mounts


@needs_real
def test_roof_gear_and_billboards_stand_wholly_on_their_roof() -> None:
    from tests.plaza_world import body_points
    from your_package.bl.osm_plan_geom import point_in_polygon

    w = load_world()
    owners = {b.osm_id: b for b in w.plan.buildings}
    names = {fine_ref(n) for n in ("roof_tank", "roof_unit", "billboard_frame_a")}
    items = [a for a in w.plan.attachments if a.name in names]
    assert len(items) >= 20
    for a in items:
        assert all(point_in_polygon(p, owners[a.anchor].outline) for p in body_points(a)), a.name
