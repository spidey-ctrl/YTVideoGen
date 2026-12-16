"""The Asset Library as the renderer sees it: which code and drawings make up each asset."""

import importlib.util
import json
from fnmatch import fnmatch
from pathlib import Path

from studio.config import REPO_ROOT

INDEX = REPO_ROOT / "assets" / "index.json"


def assets() -> dict:
    return {asset["id"]: asset for asset in json.loads(INDEX.read_text(encoding="utf-8"))["assets"]}


def drawing_scripts() -> list:
    """Each asset's own drawing code, for the assets that have any."""
    return sorted(REPO_ROOT / asset["draw"] for asset in assets().values() if "draw" in asset)


def draw(folder: Path) -> None:
    for path in drawing_scripts():
        spec = importlib.util.spec_from_file_location(f"drawing_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.draw(folder)


def with_what_they_use(wanted: list) -> list:
    """The wanted assets plus every asset those are built from, sorted. Unknown ids raise KeyError."""
    known, found, queue = assets(), set(), list(wanted)
    while queue:
        name = queue.pop()
        if name not in found:
            found.add(name)
            queue += known[name].get("uses", [])
    return sorted(found)


def contents(wanted: list, textures: Path) -> list:
    """The bytes of everything the wanted assets are made of, for hashing.

    A drawing that no asset claims counts for all of them, so that it cannot be missed.
    """
    known = assets()
    drawings = sorted(path for path in textures.glob("*.png"))
    claimed = {path for asset in known.values() for path in drawings
               if any(fnmatch(path.name, pattern) for pattern in asset.get("textures", []))}
    parts = []
    for name in wanted:
        parts.append((REPO_ROOT / known[name]["source"]).read_bytes())
        for pattern in known[name].get("textures", []):
            matches = [path for path in drawings if fnmatch(path.name, pattern)]
            if not matches:
                raise FileNotFoundError(f"asset {name}: no drawing matches {pattern}")
            parts += [path.read_bytes() for path in matches]
    return parts + [path.read_bytes() for path in drawings if path not in claimed]
