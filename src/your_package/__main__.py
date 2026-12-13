import argparse
import sys
import time
from pathlib import Path

from your_package.blender_process import run_blender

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
    ns = parser.parse_args()
    return build(ns.world, ns.skip_render, ns.samples)


if __name__ == "__main__":
    sys.exit(main())
