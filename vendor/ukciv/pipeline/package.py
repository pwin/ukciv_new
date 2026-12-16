"""Build the deploy package: one file, ukciv.zip in the project root. It unzips to a ukciv/ folder holding the static
site, ready to upload as /ukciv/. (dist/ukciv/ is the same folder unzipped, kept for local testing.)

The site gets a copy of the source code as ukciv-source.zip, linked from the in-app help, so anyone can download,
run and remix it. Both zips are deterministic (sorted entries, fixed timestamps), so rebuilding from unchanged files
gives byte-identical archives.
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from .core.paths import ROOT, WEB

NAME = "ukciv"
DIST = ROOT / "dist"
SITE = DIST / NAME
SOURCE_ZIP = f"{NAME}-source.zip"

# What goes into the source zip (relative to ROOT). Downloads, caches and build output are left out: anyone can
# recreate them with `uv run python -m pipeline all`.
SOURCE_ITEMS = ["README.md", "LICENSE", "pyproject.toml", "uv.lock", ".gitignore", "docs", "edge", "pipeline", "tests",
                "web"]
SKIP_NAMES = {"__pycache__", ".DS_Store"}
# Left out of the source zip: the original US README's screenshots (about 5 MB; they are in usaciv-source.zip). Every
# publish adds the zip to the site's git history, so it stays small.
SOURCE_SKIP = {"docs/images"}
SKIP_SUFFIXES = {".pyc", ".part"}
# Dev-only pages (art gallery, trailer maker) ship in the source zip but not on the public site.
SITE_SKIP_DIRS = {"dev"}
# A local snapshot of the live feed (`node edge/snapshot.js > web/live.json`), for previewing without Cloudflare.
# On the site, live.json is the Pages Function below.
LOCAL_ONLY = {"live.json"}
# The Pages Function, copied to dist/functions/ in the layout Cloudflare Pages expects at the site's root: the site
# serves it at /experiments/ukciv/live.json.
FUNCTION = ("edge/live.json.js", "functions/experiments/ukciv/live.json.js")

ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def _files(base: Path, rel_items):
    for item in rel_items:
        p = base / item
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not (SKIP_NAMES & set(f.relative_to(base).parts)) and f.suffix not in SKIP_SUFFIXES:
                    yield f


def _zip(path: Path, files, base: Path, prefix: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".zip.part")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(set(files), key=lambda f: f.relative_to(base).as_posix()):
            info = zipfile.ZipInfo(f"{prefix}/{f.relative_to(base).as_posix()}", ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes(), compresslevel=9)
    tmp.replace(path)
    return path.stat().st_size


def cmd_package() -> None:
    missing = [p for p in ("data/cities.json", "data/world.json", "index.html") if not (WEB / p).exists()]
    if missing:
        raise SystemExit(f"web/ is incomplete ({', '.join(missing)} missing): run `uv run python -m pipeline all` first")
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)

    # 1. The site: web/ without the dev pages.
    n_site = 0
    for f in _files(WEB, ["."]):
        rel = f.relative_to(WEB)
        if rel.parts[0] in SITE_SKIP_DIRS or rel.as_posix() in LOCAL_ONLY:
            continue
        dst = SITE / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
        n_site += 1

    # 2. The source code, served next to the site.
    def left_out(f: Path) -> bool:
        rel = f.relative_to(ROOT).as_posix()
        return any(rel.startswith(d + "/") for d in SOURCE_SKIP) or rel in {f"web/{n}" for n in LOCAL_ONLY}

    src_files = [f for f in _files(ROOT, SOURCE_ITEMS) if not left_out(f)]
    src_size = _zip(SITE / SOURCE_ZIP, src_files, ROOT, NAME)

    # 3. The Pages Function, outside the static folder.
    fn_src, fn_dst = ROOT / FUNCTION[0], DIST / FUNCTION[1]
    if (DIST / "functions").exists():
        shutil.rmtree(DIST / "functions")
    fn_dst.parent.mkdir(parents=True)
    shutil.copy2(fn_src, fn_dst)

    # 4. The whole site as one zip, for uploading.
    bundle = ROOT / f"{NAME}.zip"
    site_size = _zip(bundle, _files(SITE, ["."]), SITE, NAME)
    (DIST / f"{NAME}-site.zip").unlink(missing_ok=True)  # older layout

    mb = lambda b: f"{b / 1e6:.1f} MB"
    print(f"{bundle.name}  ({mb(site_size)})  ← upload this: it unzips to {NAME}/ ({n_site} site files + {SOURCE_ZIP})")
    print(f"  {SOURCE_ZIP}: {len(src_files)} files, {mb(src_size)}")
    print(f"  {fn_dst.relative_to(ROOT)}: the live.json Pages Function (copy dist/functions/ to the site's root)")
