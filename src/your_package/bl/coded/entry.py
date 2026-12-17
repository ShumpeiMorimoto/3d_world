import argparse
import json
import sys
import time
import traceback
from dataclasses import asdict
from pathlib import Path

SRC = Path(__file__).resolve().parents[3]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import bpy  # noqa: E402

from your_package.bl.coded import discover  # noqa: E402
from your_package.bl.coded.check import bbox, check_mesh  # noqa: E402
from your_package.bl.coded.check_blank import blank_metric  # noqa: E402
from your_package.bl.coded.check_richness import richness_metrics  # noqa: E402
from your_package.bl.coded.glb_export import export_glb  # noqa: E402
from your_package.bl.coded.prim import Kit  # noqa: E402
from your_package.bl.coded.references import kenney_items  # noqa: E402
from your_package.bl.coded.report import AssetReport  # noqa: E402
from your_package.bl.coded.sheet import SheetItem, render_sheet  # noqa: E402
from your_package.bl.coded.style import STYLE  # noqa: E402
from your_package.bl.coded.swatch import write_colormap  # noqa: E402


def build_one(theme: str, stem: str, colormap: Path, glb_dir: Path) -> AssetReport:
    started = time.perf_counter()
    module = discover.load(theme, stem)
    spec = module.SPEC
    report = AssetReport(spec.name, spec.kind)
    try:
        kit = Kit()
        module.build(kit)
        data = kit.mesh_data()
        results = check_mesh(spec, data)
        report.failures = [f"{r.name}: {r.detail}" for r in results if not r.ok]
        report.tris = len(data.tris)
        report.colors = len(set(data.colors))
        if STYLE[spec.kind].side_checked and data.tris:
            report.blank = blank_metric(data)
        if spec.grade != "std" and data.tris:
            rich = richness_metrics(data.verts, data.tris)
            report.nonaxis, report.feat, report.tiny = rich.nonaxis, rich.feat_edge, rich.tiny
        if data.verts:
            lo, hi = bbox(data)
            report.size = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
            export_glb(data, spec.name, colormap, glb_dir / f"{spec.name}.glb")
    except Exception:
        report.error = traceback.format_exc()
    report.seconds = time.perf_counter() - started
    return report


def render_sheets(reports: list[AssetReport], glb_dir: Path, sheet_dir: Path, kenney: Path) -> None:
    n = 0
    for kind in STYLE:
        group = sorted((r for r in reports if r.kind == kind and r.tris), key=lambda r: r.name)
        step = STYLE[kind].per_sheet
        for i in range(0, len(group), step):
            chunk = group[i : i + step]
            items = [SheetItem(r.name, glb_dir / f"{r.name}.glb") for r in chunk]
            items += kenney_items(kenney, kind)
            n += 1
            render_sheet(items, sheet_dir / f"sheet_{n}.png")


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("theme")
    parser.add_argument("--glb-dir", required=True)
    parser.add_argument("--sheet-dir", required=True)
    parser.add_argument("--colormap", required=True)
    parser.add_argument("--kenney", required=True)
    parser.add_argument("--only", default="")
    parser.add_argument("--no-sheet", action="store_true")
    ns = parser.parse_args(argv)
    glb_dir, sheet_dir = Path(ns.glb_dir), Path(ns.sheet_dir)
    glb_dir.mkdir(parents=True, exist_ok=True)
    only = {s for s in ns.only.split(",") if s}
    stems = [s for s in discover.list_assets(ns.theme) if not only or s in only]
    colormap = glb_dir / "colormap.png"
    write_colormap(Path(ns.colormap), colormap)
    reports = [build_one(ns.theme, s, colormap, glb_dir) for s in stems]
    (glb_dir / "results.json").write_text(
        json.dumps([asdict(r) for r in reports], indent=1), encoding="utf-8"
    )
    if not ns.no_sheet:
        sheet_dir.mkdir(parents=True, exist_ok=True)
        for old in sheet_dir.glob("sheet_*.png"):
            old.unlink()
        render_sheets(reports, glb_dir, sheet_dir, Path(ns.kenney))
    bpy.ops.wm.read_factory_settings(use_empty=True)


main()
