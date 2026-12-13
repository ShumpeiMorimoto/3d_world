import json
import os
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
USER_AGENT = "world-probe/0.1"
MARKER = ".complete.json"

downloaded_bytes = 0


def cache_root() -> Path:
    override = os.environ.get("POLYHAVEN_CACHE")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / ".cache" / "polyhaven"


def _open(url: str):
    return urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=120
    )


def fetch_json(url: str) -> dict:
    with _open(url) as resp:
        return json.load(resp)


def download(url: str, dest: Path) -> None:
    global downloaded_bytes
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    with _open(url) as resp, part.open("wb") as fh:
        while chunk := resp.read(1 << 20):
            fh.write(chunk)
            downloaded_bytes += len(chunk)
    part.replace(dest)


def _cached(folder: Path) -> list[str] | None:
    marker = folder / MARKER
    if not marker.exists():
        return None
    names: list[str] = json.loads(marker.read_text(encoding="utf-8"))
    if all((folder / n).exists() for n in names):
        return names
    return None


def _fetch_all(folder: Path, files: dict[str, str]) -> None:
    for rel, url in files.items():
        target = folder / rel
        if not target.exists():
            download(url, target)
    (folder / MARKER).write_text(json.dumps(sorted(files)), encoding="utf-8")


def ensure_model(asset_id: str, res: str = "1k") -> Path:
    folder = cache_root() / "models" / asset_id / res
    if _cached(folder) is None:
        entry = fetch_json(f"{API}/files/{asset_id}")["gltf"][res]["gltf"]
        files = {Path(entry["url"]).name: entry["url"]}
        files.update({rel: inc["url"] for rel, inc in entry["include"].items()})
        _fetch_all(folder, files)
    return next(folder.glob("*.gltf"))


def ensure_texture(
    asset_id: str, maps: tuple[str, ...] = ("Diffuse", "nor_gl", "Rough"), res: str = "2k"
) -> dict[str, Path]:
    folder = cache_root() / "textures" / asset_id / res
    if _cached(folder) is None:
        index = fetch_json(f"{API}/files/{asset_id}")
        _fetch_all(folder, {f"{name}.jpg": index[name][res]["jpg"]["url"] for name in maps})
    return {name: folder / f"{name}.jpg" for name in maps}


def ensure_hdri(asset_id: str, res: str = "2k") -> Path:
    folder = cache_root() / "hdris" / asset_id / res
    if _cached(folder) is None:
        url = fetch_json(f"{API}/files/{asset_id}")["hdri"][res]["hdr"]["url"]
        _fetch_all(folder, {Path(url).name: url})
    return next(folder.glob("*.hdr"))
