import argparse
import importlib
import json
import sys
import time
from pathlib import Path

SRC = Path(__file__).resolve().parents[2]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import bpy  # noqa: E402

from your_package import polyhaven  # noqa: E402
from your_package.bl import (  # noqa: E402
    export_gltf,
    player_start,
    render,
    sky_hdr,
    stats,
    viewer_env,
)


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("world")
    parser.add_argument("out_dir")
    parser.add_argument("--samples", type=int, default=128)
    parser.add_argument("--skip-render", action="store_true")
    ns = parser.parse_args(argv)

    out = Path(ns.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    timings: dict[str, float] = {}

    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = time.perf_counter()
    module = importlib.import_module(f"your_package.bl.worlds.{ns.world}")
    setup = module.build()
    timings["build_s"] = time.perf_counter() - t
    player_start.add_player_start(setup.start)

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{ns.world}.blend"))

    if not ns.skip_render:
        device = render.configure(ns.samples, exposure=setup.exposure)
        print(f"[render] device={device} samples={ns.samples}", file=sys.stderr)
        for cam_name, cam in setup.cameras.items():
            t = time.perf_counter()
            render.render_to(cam, str(out / f"render_{cam_name}.png"))
            timings[f"render_{cam_name}_s"] = time.perf_counter() - t

    t = time.perf_counter()
    glb = out / f"{ns.world}.glb"
    export_gltf.export_glb(str(glb), setup.glb_skip_collections, setup.export_lights)
    timings["export_s"] = time.perf_counter() - t

    if setup.sky_hdr:
        t = time.perf_counter()
        sky_hdr.bake_equirect_hdr(out / f"{ns.world}_sky.hdr")
        timings["sky_hdr_s"] = time.perf_counter() - t

    if setup.viewer_env is not None:
        viewer_env.write_viewer_env(out / f"{ns.world}_env.json", setup.viewer_env)

    report = {
        **timings,
        "downloaded_mb": polyhaven.downloaded_bytes / 1e6,
        "glb_mb": glb.stat().st_size / 1e6,
        **stats.scene_stats(),
    }
    (out / "stats.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("[stats] " + json.dumps(report))


main()
