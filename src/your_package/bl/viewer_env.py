import json
from pathlib import Path

ViewerEnv = dict[str, bool | float | list[float]]

KEYS = {
    "glow": bool,
    "glow_intensity": float,
    "glow_bloom": float,
    "fog_density": float,
    "fog_color": list,
    "volumetric_fog": bool,
    "volumetric_fog_density": float,
    "ssr": bool,
    "sky_energy": float,
    "ambient_energy": float,
    "exposure": float,
}


def validate(env: ViewerEnv) -> None:
    for key, value in env.items():
        kind = KEYS.get(key)
        if kind is None:
            raise ValueError(f"unknown viewer_env key: {key}")
        if kind is float and (isinstance(value, bool) or not isinstance(value, int | float)):
            raise ValueError(f"viewer_env[{key}] must be a number")
        if kind is bool and not isinstance(value, bool):
            raise ValueError(f"viewer_env[{key}] must be a bool")
        if kind is list and not (isinstance(value, list) and len(value) == 3):
            raise ValueError(f"viewer_env[{key}] must be [r, g, b]")


def write_viewer_env(path: Path, env: ViewerEnv) -> None:
    validate(env)
    path.write_text(json.dumps(env, indent=2), encoding="utf-8")
