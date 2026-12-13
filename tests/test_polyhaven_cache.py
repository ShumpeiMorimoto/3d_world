from pathlib import Path

import pytest

from your_package import polyhaven

INDEX = {
    "gltf": {
        "1k": {
            "gltf": {
                "url": "https://dl.example/a/rock_1k.gltf",
                "include": {
                    "textures/rock_diff_1k.jpg": {"url": "https://dl.example/a/rock_diff.jpg"},
                    "rock.bin": {"url": "https://dl.example/a/rock.bin"},
                },
            }
        }
    }
}


@pytest.fixture
def calls(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    monkeypatch.setenv("POLYHAVEN_CACHE", str(tmp_path))
    made: list[str] = []

    def fake_fetch_json(url: str) -> dict:
        made.append(url)
        return INDEX

    def fake_download(url: str, dest: Path) -> None:
        made.append(url)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"x")

    monkeypatch.setattr(polyhaven, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(polyhaven, "download", fake_download)
    return made


def test_model_include_keeps_relative_paths(calls: list[str], tmp_path: Path) -> None:
    gltf = polyhaven.ensure_model("rock", "1k")
    assert gltf == tmp_path / "models" / "rock" / "1k" / "rock_1k.gltf"
    assert (gltf.parent / "textures" / "rock_diff_1k.jpg").exists()
    assert (gltf.parent / "rock.bin").exists()


def test_cached_model_makes_no_network_calls(calls: list[str]) -> None:
    polyhaven.ensure_model("rock", "1k")
    calls.clear()
    polyhaven.ensure_model("rock", "1k")
    assert calls == []


def test_missing_file_triggers_redownload(calls: list[str]) -> None:
    gltf = polyhaven.ensure_model("rock", "1k")
    (gltf.parent / "rock.bin").unlink()
    calls.clear()
    polyhaven.ensure_model("rock", "1k")
    assert calls
