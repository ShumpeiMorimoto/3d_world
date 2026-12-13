import csv
import glob
import os
import statistics
import sys

COLS = ("FrameTime", "GPUTime", "RenderThreadTime", "GameThreadTime")


def _num(v: str | None) -> float | None:
    try:
        return float(v) if v else None
    except ValueError:
        return None


COLS = ("FrameTime", "GPUTime", "RenderThreadTime", "GameThreadTime")


def _num(v: str | None) -> float | None:
    try:
        return float(v) if v else None
    except ValueError:
        return None


def summarize(path: str) -> dict[str, float]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    cols = {k: [x for r in rows if (x := _num(r.get(k))) is not None] for k in COLS}
    cols = {k: v[len(v) // 10 :] for k, v in cols.items()}
    out = {k: statistics.mean(v) for k, v in cols.items() if v}
    out["fps"] = 1000.0 / out["FrameTime"]
    out["frames"] = float(len(rows))
    return out


def main() -> None:
    csv_dir = sys.argv[1]
    files = sorted(glob.glob(os.path.join(csv_dir, "*.csv")), key=os.path.getmtime)
    for p in files:
        s = summarize(p)
        print(os.path.basename(p), " ".join(f"{k}={v:.2f}" for k, v in s.items()))


main()
