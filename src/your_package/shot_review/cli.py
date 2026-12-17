import sys
from pathlib import Path

from your_package.shot_review.png_io import read_grid
from your_package.shot_review.report import format_table
from your_package.shot_review.verdict import Review, review_grid


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        files += sorted(p.glob("*.png")) if p.is_dir() else [p]
    return files


def run_review(paths: list[str]) -> int:
    rows: list[tuple[str, Review]] = []
    for f in collect(paths):
        try:
            rows.append((f.name, review_grid(read_grid(f))))
        except (OSError, ValueError) as e:
            print(f"skip {f}: {e}", file=sys.stderr)
    print(format_table(rows))
    return 1 if any(r.defects for _, r in rows) else 0
