import json

import pytest

from your_package.bl.viewer_env import write_viewer_env


def test_writes_schema_keys(tmp_path) -> None:
    path = tmp_path / "w_env.json"
    write_viewer_env(path, {"glow": True, "fog_color": [0.0, 0.1, 0.2], "exposure": 1.0})
    assert json.loads(path.read_text(encoding="utf-8"))["glow"] is True


def test_rejects_unknown_key_and_bad_types(tmp_path) -> None:
    with pytest.raises(ValueError):
        write_viewer_env(tmp_path / "a.json", {"bloom": True})
    with pytest.raises(ValueError):
        write_viewer_env(tmp_path / "b.json", {"glow": 1.0})
    with pytest.raises(ValueError):
        write_viewer_env(tmp_path / "c.json", {"fog_color": [0.1]})
