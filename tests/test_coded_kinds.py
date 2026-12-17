import ast
import itertools
import re
from pathlib import Path

import pytest

from tests.test_coded_sides import MeshData, add_box
from your_package.bl.coded import palette
from your_package.bl.coded.check import check_mesh, check_sides
from your_package.bl.coded.palette import CAPACITY, CELLS, EXTRA_RGB, NAMES, PAL
from your_package.bl.coded.report import AssetReport, format_table, pass_rates
from your_package.bl.coded.spec import Spec
from your_package.bl.coded.style import STYLE, KindStyle


def test_tower_is_side_checked_and_plain_box_fails() -> None:
    mesh = MeshData([], [], [])
    add_box(mesh, (0, 0, 0), (6.0, 5.0, 3.0), 0)
    assert not check_sides(Spec("t", "tower", (6.0, 5.0, 3.0)), mesh).ok


def test_vehicle_and_tower_styles_exist() -> None:
    assert STYLE["tower"].max_tris > STYLE["building"].max_tris
    assert STYLE["vehicle"].max_tris > STYLE["prop"].max_tris


def test_swatch_cells_are_unique_and_inside_free_rows() -> None:
    cells = [PAL[name] for name in EXTRA_RGB]
    assert len(set(cells)) == len(cells)
    assert all(16 <= y <= 112 and 16 <= x <= 496 for x, y in cells)


def test_swatch_capacity_and_non_overlap() -> None:
    assert CAPACITY >= 160
    assert len(set(CELLS)) == CAPACITY
    for (x1, y1), (x2, y2) in itertools.combinations(CELLS, 2):
        assert abs(x1 - x2) >= 16 or abs(y1 - y2) >= 16


def test_first_64_swatch_cells_keep_their_original_positions() -> None:
    rows = (48, 80, 112, 16)
    for i, name in enumerate(list(EXTRA_RGB)[:64]):
        block, j = divmod(i, 32)
        assert PAL[name] == (16 + 32 * block + 64 * (j % 8), rows[j // 8])


def test_palette_names_are_not_duplicated() -> None:
    tree = ast.parse(Path(palette.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = [k.value for k in node.keys if isinstance(k, ast.Constant)]
            assert len(keys) == len(set(keys))
    assert len(NAMES) == len(EXTRA_RGB) + 23
    assert len(NAMES) == len(set(NAMES))


def _fake_kind(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(
        STYLE,
        "zeppelin",
        KindStyle(
            max_tris=100,
            max_colors=3,
            min_bevel=0.02,
            side_checked=True,
            per_sheet=2,
            refs=(("car-kit", "sedan", 0),),
        ),
    )


def test_new_kind_is_handled_everywhere_by_one_table_entry(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_kind(monkeypatch)
    spec = Spec("z", "zeppelin", (6.0, 5.0, 3.0))
    mesh = MeshData([], [], [])
    add_box(mesh, (0, 0, 0), (6.0, 5.0, 3.0), 0)
    results = {r.name: r for r in check_mesh(spec, mesh)}
    assert results["tris"].ok and not results["sides"].ok

    rows = [AssetReport("z", "zeppelin"), AssetReport("a", "prop")]
    lines = format_table(rows).splitlines()
    assert lines[-1].startswith("z") and lines[-2].startswith("a")
    assert pass_rates(rows) == "pass: prop 1/1, zeppelin 1/1"


def test_kind_names_are_listed_only_in_style_table() -> None:
    coded = Path(__file__).resolve().parents[1] / "src/your_package/bl/coded"
    files = [p for p in coded.glob("*.py") if p.name != "style.py"]
    files.append(coded.parents[1] / "coded_run.py")
    quoted = re.compile("[\"'](" + "|".join(STYLE) + ")[\"']")
    leaks = [p.name for p in files if quoted.search(p.read_text("utf-8"))]
    assert leaks == []
