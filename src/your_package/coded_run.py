import json
import time
from pathlib import Path

from your_package.bl.coded.report import AssetReport, format_table, pass_rates
from your_package.blender_process import run_blender

PKG = Path(__file__).resolve().parent
REPO = PKG.parents[1]
COLORMAP = REPO / ".cache/assets/kenney/fantasy-town-kit/x/Models/GLB format/Textures/colormap.png"
KENNEY = REPO / ".cache/assets/kenney"


def run_theme(theme: str, only: str = "", no_sheet: bool = False) -> int:
    if not (PKG / "bl" / "coded" / theme).is_dir():
        print(f"unknown theme {theme!r}")
        return 2
    glb_dir = REPO / ".cache/assets/coded" / theme
    sheet_dir = REPO / ".scratch/coded" / theme
    args = [
        theme,
        "--glb-dir",
        str(glb_dir),
        "--sheet-dir",
        str(sheet_dir),
        "--colormap",
        str(COLORMAP),
        "--kenney",
        str(KENNEY),
        "--only",
        only,
    ]
    if no_sheet:
        args.append("--no-sheet")
    results = glb_dir / "results.json"
    results.unlink(missing_ok=True)
    started = time.perf_counter()
    code = run_blender(PKG / "bl" / "coded" / "entry.py", args)
    if code != 0 or not results.exists():
        print(f"blender failed: exit={code}")
        return 1
    rows = [AssetReport.from_json(r) for r in json.loads(results.read_text("utf-8"))]
    print(format_table(rows))
    print(pass_rates(rows))
    print(f"coded {theme}: {time.perf_counter() - started:.1f}s glb={glb_dir} sheets={sheet_dir}")
    return 0 if all(r.ok for r in rows) else 1
