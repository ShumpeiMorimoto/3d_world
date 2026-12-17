import importlib
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent


def list_assets(theme: str) -> list[str]:
    folder = HERE / theme
    return sorted(p.stem for p in folder.glob("*.py") if not p.stem.startswith("_"))


def load(theme: str, stem: str) -> ModuleType:
    return importlib.import_module(f"your_package.bl.coded.{theme}.{stem}")
