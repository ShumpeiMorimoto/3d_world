import argparse
import sys
import time
from pathlib import Path

from your_package.blender_process import run_blender
from your_package.coded_run import run_theme
from your_package.osm.cli import run_osm
from your_package.shot_review.cli import run_review

PKG = Path(__file__).resolve().parent
REPO = PKG.parents[1]


def build(world: str, skip_render: bool, samples: int) -> int:
    if not (PKG / "bl" / "worlds" / f"{world}.py").exists():
        known = sorted(p.stem for p in (PKG / "bl" / "worlds").glob("*.py") if p.stem != "__init__")
        print(f"unknown world {world!r}; available: {', '.join(known)}", file=sys.stderr)
        return 2
    out_dir = REPO / ".scratch" / "worlds" / world
    out_dir.mkdir(parents=True, exist_ok=True)
    args = [world, str(out_dir), "--samples", str(samples)]
    if skip_render:
        args.append("--skip-render")
    started = time.perf_counter()
    code = run_blender(PKG / "bl" / "entry.py", args)
    print(f"build {world}: exit={code} wall={time.perf_counter() - started:.1f}s -> {out_dir}")
    return code


def main() -> int:
    parser = argparse.ArgumentParser(prog="your_package")
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build a world with Blender")
    b.add_argument("world")
    b.add_argument("--skip-render", action="store_true")
    b.add_argument("--samples", type=int, default=128)
    c = sub.add_parser("coded", help="build and check coded low-poly assets of a theme")
    c.add_argument("theme")
    c.add_argument("--only", default="")
    c.add_argument("--no-sheet", action="store_true")
    r = sub.add_parser("review-shots", help="check pose screenshots for haze")
    r.add_argument("paths", nargs="+")
    o = sub.add_parser("osm", help="fetch OpenStreetMap data of an area and draw a top view")
    o.add_argument("area")
    o.add_argument("--force", action="store_true")
    o.add_argument("--elev", action="store_true", help="GSI elevation grid, measurements, elev.png")
    ns = parser.parse_args()
    if ns.cmd == "osm":
        return run_osm(REPO, ns.area, ns.force, ns.elev)
    if ns.cmd == "review-shots":
        return run_review(ns.paths)
    if ns.cmd == "coded":
        return run_theme(ns.theme, ns.only, ns.no_sheet)
    return build(ns.world, ns.skip_render, ns.samples)


if __name__ == "__main__":
    sys.exit(main())
