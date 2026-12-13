from pathlib import Path

import pytest

from your_package import blender_process


def test_env_var_wins_over_install_glob(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BLENDER_EXE", "D:/custom/blender.exe")
    monkeypatch.setattr(blender_process.glob, "glob", lambda _: ["C:/x/Blender 5.2/blender.exe"])
    assert blender_process.find_blender() == Path("D:/custom/blender.exe")


def test_glob_fallback_picks_newest_version(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BLENDER_EXE", raising=False)
    found = [
        "C:/B/Blender 4.2/blender.exe",
        "C:/B/Blender 5.2/blender.exe",
        "C:/B/Blender 5.10/blender.exe",
    ]
    monkeypatch.setattr(blender_process.glob, "glob", lambda _: found)
    assert blender_process.find_blender() == Path("C:/B/Blender 5.10/blender.exe")


def test_missing_blender_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BLENDER_EXE", raising=False)
    monkeypatch.setattr(blender_process.glob, "glob", lambda _: [])
    with pytest.raises(FileNotFoundError):
        blender_process.find_blender()
