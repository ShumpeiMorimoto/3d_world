import json
from pathlib import Path

from your_package.bl.osm_plan_landmarks import LANDMARKS
from your_package.osm.areas import Area
from your_package.osm.elev_build import GRID_STEP_M, count_missing, sample_raw
from your_package.osm.elev_fetch import MARGIN_M, cache_dir, fetch_tiles
from your_package.osm.elev_field import HeightField
from your_package.osm.elev_render import write_elev_png
from your_package.osm.elev_report import full_report
from your_package.osm.elev_smooth import fill_holes, smooth
from your_package.osm.fetch import fetch_area
from your_package.osm.parse import parse_osm

MEDIAN_R = 1
BOX_R = 1
BOX_PASSES = 2
SOURCE = "dem5a z15 text"


def _meta() -> dict[str, str | float | int]:
    return {
        "source": SOURCE,
        "step": GRID_STEP_M,
        "margin": MARGIN_M,
        "median_r": MEDIAN_R,
        "box_r": BOX_R,
        "box_passes": BOX_PASSES,
    }


def build_fields(repo: Path, area: Area, force: bool) -> tuple[HeightField, HeightField, int]:
    """(raw, smooth, missing-before-fill); smooth is read from cache when its recipe matches."""
    tiles = fetch_tiles(repo, area, force)
    lo, n, sampled = sample_raw(area, tiles, MARGIN_M)
    missing = count_missing(sampled)
    filled = fill_holes(sampled, n, n)
    raw = HeightField(lo, lo, GRID_STEP_M, n, n, tuple(filled))
    path = cache_dir(repo, area) / "height.json"
    if path.exists() and not force:
        cached, meta = HeightField.load(path)
        if meta == _meta() and (cached.nx, cached.x0) == (n, lo):
            return raw, cached, missing
    smoothed = smooth(filled, n, n, MEDIAN_R, BOX_R, BOX_PASSES)
    field = HeightField(lo, lo, GRID_STEP_M, n, n, tuple(smoothed))
    field.save(path, _meta())
    return raw, field, missing


def run_elev(repo: Path, area: Area, force: bool) -> int:
    raw, field, missing = build_fields(repo, area, force)
    with fetch_area(repo, area, False).open(encoding="utf-8") as f:
        data = parse_osm(json.load(f), area)
    text = full_report(area, data, raw, field, tuple(LANDMARKS))
    out = repo / ".scratch" / "osm" / area.name
    out.mkdir(parents=True, exist_ok=True)
    (out / "elev_report.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    lo = min(field.values)
    hi = max(field.values)
    png = write_elev_png(field, data, lo, hi, out)
    print(f"grid {field.nx}x{field.ny} step {field.step} m, missing before fill: {missing}")
    print(text)
    print(f"png: {png}\nreport: {out / 'elev_report.txt'}")
    print(f"height field: {cache_dir(repo, area) / 'height.json'}")
    return 0
