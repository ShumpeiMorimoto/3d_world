import glob
import os
import subprocess
from pathlib import Path

_DEFAULT_GLOB = "C:/Program Files/Blender Foundation/Blender */blender.exe"


def _version_key(path: str) -> tuple[int, ...]:
    folder = Path(path).parent.name
    return tuple(int(p) for p in folder.split()[-1].split(".") if p.isdigit())


def find_blender() -> Path:
    env = os.environ.get("BLENDER_EXE")
    if env:
        return Path(env)
    found = sorted(glob.glob(_DEFAULT_GLOB), key=_version_key)
    if not found:
        raise FileNotFoundError("blender.exe not found; set BLENDER_EXE")
    return Path(found[-1])


def run_blender(script: Path, script_args: list[str]) -> int:
    cmd = [
        str(find_blender()),
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        str(script),
        "--",
        *script_args,
    ]
    return subprocess.run(cmd, check=False).returncode
