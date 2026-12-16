"""Pin and vendor the ukciv site's code (ukciv-source.zip, MIT licence).

`vendor/ukciv.pin.json` names the archive's URL and sha256 and which of its files this project keeps.

* `fetch` downloads the archive (or takes a local copy with `source`), refuses it unless its checksum
  matches the pin, and extracts the kept files into `vendor/ukciv/`. It records each extracted file's
  sha256 in `vendor/ukciv.files.json`.
* `verify` checks `vendor/ukciv/` against that record, so an edited or missing file is caught.

Moving the pin to a newer archive is deliberate: edit the pin's sha256, bytes and retrieved date after
reviewing what changed, then run `fetch` again.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import shutil
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

from . import config

PIN_FILE = config.VENDOR_DIR / "ukciv.pin.json"
FILES_RECORD = config.VENDOR_DIR / "ukciv.files.json"
TARGET_DIR = config.VENDOR_DIR / "ukciv"
CACHE = config.RAW_DIR / "vendor"
USER_AGENT = "ukciv-kg/0.1 (data pipeline)"


class PinError(RuntimeError):
    """The archive does not match the pin, or the vendored tree does not match its record."""


def load_pin() -> dict:
    return json.loads(PIN_FILE.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _download(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    part = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(request, timeout=60) as response, part.open("wb") as out:
        shutil.copyfileobj(response, out)
    part.replace(dest)
    return dest


def _kept(name: str, pin: dict) -> bool:
    return any(fnmatch.fnmatchcase(name, p) for p in pin["include"]) and not any(
        fnmatch.fnmatchcase(name, p) for p in pin["exclude"]
    )


def _safe_relative(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or ":" in name:
        raise PinError(f"unsafe path in archive: {name!r}")
    return path


def check_archive(archive: Path, pin: dict) -> None:
    size, digest = archive.stat().st_size, sha256_file(archive)
    if digest != pin["sha256"] or size != pin["bytes"]:
        raise PinError(
            f"{archive} does not match the pin: sha256 {digest} ({size:,} bytes), "
            f"pinned {pin['sha256']} ({pin['bytes']:,} bytes). If the site has published a new "
            f"archive, review it and move the pin deliberately."
        )


def fetch(source: Path | None = None) -> list[dict]:
    """Get the pinned archive, check it, and extract the kept files. Returns the file record."""
    pin = load_pin()
    archive = CACHE / pin["name"]
    if source is not None:
        archive.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, archive)
    elif not archive.exists():
        _download(pin["url"], archive)
    check_archive(archive, pin)

    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR)
    record = []
    prefix = pin["strip_prefix"]
    with zipfile.ZipFile(archive) as z:
        for info in sorted(z.infolist(), key=lambda i: i.filename):
            if info.is_dir() or not info.filename.startswith(prefix):
                continue
            rel = _safe_relative(info.filename[len(prefix):])
            if not _kept(rel.as_posix(), pin):
                continue
            dest = TARGET_DIR.joinpath(*rel.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            data = z.read(info)
            dest.write_bytes(data)
            record.append({"path": rel.as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})

    FILES_RECORD.write_text(
        json.dumps({"archive_sha256": pin["sha256"], "files": record}, indent=1) + "\n", encoding="utf-8"
    )
    return record


def verify() -> list[str]:
    """Problems with the vendored tree, or an empty list if it matches its record and the pin."""
    pin = load_pin()
    if not FILES_RECORD.exists():
        return [f"{FILES_RECORD.name} is missing: run `ukciv-kg vendor fetch`"]
    recorded = json.loads(FILES_RECORD.read_text(encoding="utf-8"))
    problems = []
    if recorded["archive_sha256"] != pin["sha256"]:
        problems.append("vendor/ukciv was extracted from a different archive than the pin names")
    expected = {f["path"]: f["sha256"] for f in recorded["files"]}
    # Bytecode is never vendored (the pin excludes it), so a __pycache__ left by running the site's code is ignored.
    present = {p.relative_to(TARGET_DIR).as_posix() for p in TARGET_DIR.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}
    for path in sorted(expected.keys() - present):
        problems.append(f"missing: {path}")
    for path in sorted(present - expected.keys()):
        problems.append(f"not in the record: {path}")
    for path in sorted(expected.keys() & present):
        if sha256_file(TARGET_DIR / path) != expected[path]:
            problems.append(f"changed: {path}")
    return problems
