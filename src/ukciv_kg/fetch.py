"""Publishers' files, downloaded once and pinned by sha256.

A source module says which files make up each version of each release (`sources.FileSpec`). The first
download of a file records its URL, sha256, size and retrieval time in `releases/<series>.json`, which is
in git. After that the pin is the file's identity: a later download that gives different bytes is refused,
because a changed file is a new version and must be added as one (revised_proposal.md, section 10.2).

Downloads are cached in `data/raw/<series>/<release>/<version>/<name>` (not in git) and re-checked
against the pin whenever they are used.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from . import config

PINS_DIR = config.ROOT / "releases"
USER_AGENT = "ukciv-kg/0.1 (open data knowledge graph)"
RETRIES = 3


class PinMismatch(RuntimeError):
    """A file's bytes differ from its pin: the publisher has changed it, so it is a new version."""


def pin_path(series: str) -> Path:
    return PINS_DIR / f"{series}.json"


def load_pins(series: str) -> dict:
    path = pin_path(series)
    if not path.exists():
        return {"series": series, "files": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def save_pins(pins: dict) -> None:
    PINS_DIR.mkdir(parents=True, exist_ok=True)
    pins["files"] = dict(sorted(pins["files"].items()))
    text = json.dumps(pins, indent=2, ensure_ascii=False) + "\n"
    pin_path(pins["series"]).write_text(text, encoding="utf-8", newline="\n")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def _download(url: str, dest: Path) -> None:
    """Download to `dest` through a temporary file, retrying network errors, 429 and 5xx."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, RETRIES + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=300) as response, open(part, "wb") as out:
                ctype = (response.headers.get("Content-Type") or "").lower()
                if ctype.startswith("text/html"):
                    raise RuntimeError(f"{url} returned an HTML page, not a data file")
                while chunk := response.read(1 << 20):
                    out.write(chunk)
            part.replace(dest)
            return
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            part.unlink(missing_ok=True)
            code = getattr(exc, "code", None)
            retryable = code is None or code == 429 or code >= 500
            if attempt == RETRIES or not retryable:
                raise
            time.sleep(30 if code == 429 else 2 * attempt)
        except BaseException:
            part.unlink(missing_ok=True)
            raise


def raw_path(series: str, key: str) -> Path:
    return config.RAW_DIR / series / key


def ensure(series: str, key: str, url: str, pins: dict) -> tuple[Path, dict]:
    """The cached file for `key` (release/version/name) and its pin, downloading and pinning it if need be.

    `pins` is the series' pin record, updated in place for a newly pinned file; the caller saves it.
    """
    dest = raw_path(series, key)
    pin = pins["files"].get(key)
    if pin is not None and pin["url"] != url:
        raise PinMismatch(f"{series}/{key}: the source module now gives {url}, but the pin has {pin['url']}")
    if dest.exists() and pin is not None and sha256_file(dest) == pin["sha256"]:
        return dest, pin
    print(f"  fetching {series}/{key}")
    _download(url, dest)
    sha, size = sha256_file(dest), dest.stat().st_size
    if pin is None:
        pin = {"url": url, "sha256": sha, "bytes": size,
               "retrieved": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        pins["files"][key] = pin
    elif sha != pin["sha256"]:
        changed = dest.with_name(dest.name + ".changed")
        dest.replace(changed)
        raise PinMismatch(
            f"{series}/{key}: {url} now gives sha256 {sha} ({size} bytes), not the pinned {pin['sha256']} "
            f"({pin['bytes']} bytes). The publisher has changed the file, which makes it a new version: add "
            f"the version to the source module rather than editing the pin. The new file is kept as {changed}.")
    return dest, pin
