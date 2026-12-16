"""Earlier versions of a Short, so that a Revision can be undone.

A version is kept as hard links to the files, which costs no disk space until they are remade.
That is safe because the Studio never writes into a made file: it writes a new one and swaps it in.
"""

import json
import os
import shutil
from pathlib import Path

from studio.config import REPO_ROOT

FOLDERS = ("lines", "shots", "made", "fonts")
FILES = ("voiceover.wav", "words.json", "captions.ass", "shots.txt")


def _files(root: Path, name: str):
    """The made files under root: not logs, drawings, half-written files or other versions."""
    candidates = [root / file for file in (*FILES, f"{name}.mp4", f"{name}.mp4.key")]
    candidates += [path for folder in FOLDERS for path in (root / folder).rglob("*")]
    for path in candidates:
        if path.is_file() and path.suffix not in (".log", ".part") and ".part." not in path.name \
                and path.name != "partial.png":
            yield path.relative_to(root)


def _link(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def _same_copy(a: Path, b: Path) -> bool:
    if os.path.samefile(a, b):
        return True
    sa, sb = a.stat(), b.stat()
    return sa.st_size == sb.st_size and sa.st_mtime_ns == sb.st_mtime_ns


def complete(out: Path) -> bool:
    """True when the files in out are all of one finished version."""
    record = out / "made" / "state.json"
    if not record.is_file():
        return False
    return all((out / name).is_file() for name in json.loads(record.read_text(encoding="utf-8"))["outputs"])


def numbers(out: Path) -> list:
    return sorted(int(path.name) for path in (out / "versions").glob("*") if path.name.isdigit())


def folder(out: Path, number: int) -> Path:
    return out / "versions" / f"{number:03d}"


def keep(out: Path, name: str) -> int:
    """Keep the finished version in out; returns its number. One already kept is not kept twice."""
    video = out / f"{name}.mp4"
    for number in numbers(out):
        kept = folder(out, number)
        if all((kept / file).is_file() and _same_copy(kept / file, out / file)
               for file in _files(out, name)):
            return number
    number = (numbers(out) or [0])[-1] + 1
    part = folder(out, number).with_suffix(".part")
    shutil.rmtree(part, ignore_errors=True)
    for file in _files(out, name):
        _link(out / file, part / file)
    if not (part / video.name).is_file():
        raise FileNotFoundError(f"no video to keep in {out}")
    os.replace(part, folder(out, number))
    return number


def _copy(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    shutil.copyfile(source, part)
    os.replace(part, target)


def restore(short: Path, out: Path, number: int) -> tuple:
    """Put a kept version back, with its script and Shot list.

    Returns the Studio files that have changed since that version, which are not put back, and
    the folder where the script and Shot list from just before the restore were saved.
    """
    kept = folder(out, number)
    if not kept.is_dir():
        raise FileNotFoundError(f"there is no version {number}; see --versions")
    name = short.name
    if complete(out):
        keep(out, name)
    # Edits that were never made into a version would otherwise be lost. Each restore gets its own folder.
    count = 1
    while (edits := out / "versions" / f"before_restore_{count}").exists():
        count += 1
    for file in ("script.json", "shots.json"):
        _copy(short / file, edits / file)

    for file in list(_files(out, name)):
        (out / file).unlink()
    for file in list(_files(kept, name)):
        _link(kept / file, out / file)
    for file in ("script.json", "shots.json", "state.json"):
        _copy(kept / "made" / file, short / file)

    sources = kept / "made" / "sources"
    changed = []
    for path in sorted(sources.rglob("*")):
        now = REPO_ROOT / path.relative_to(sources)
        if path.is_file() and not (now.is_file() and now.read_bytes() == path.read_bytes()):
            changed.append(path.relative_to(sources).as_posix())
    return changed, edits
