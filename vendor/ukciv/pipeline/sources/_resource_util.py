"""Helpers shared by the resource sources (EIA, MSHA): a tiny xlsx reader and checked downloads.

Not a source itself (no Source subclass), so the registry ignores it.
"""

from __future__ import annotations

import http.client
import re
import urllib.error
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Iterator

from ..core import fetch

_M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_PKG_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"


# --- downloads ----------------------------------------------------------------


def download_checked(source, url: str, rel_path: str, *, force: bool = False, magic: bytes | None = None,
                     binary: bool = False, skip_errors: bool = False) -> Path | None:
    """GET `url` via source.download (which already retries 5xx and network errors).

    Returns None when the file is not there: a 403/404/410, an HTML page instead of a file, or a
    body that does not start with `magic` (EIA redirects missing files to an HTML page, which would
    otherwise be cached as a "spreadsheet"); `binary` also rejects a text/html response up front.
    With `skip_errors`, a failure that outlasted the retries also returns None, so callers can
    move on to their next candidate URL.
    """
    try:
        path = source.download(url, rel_path, force=force, expect_binary=binary)
    except fetch.UnexpectedContentError:
        return None
    except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
        if isinstance(e, urllib.error.HTTPError) and e.code in (403, 404, 410):
            return None
        if not skip_errors:
            raise
        print(f"      {e} – skipping {url}")
        return None
    if magic is not None:
        with open(path, "rb") as f:
            if f.read(len(magic)) != magic:
                print(f"      not a {magic!r} file, discarding {rel_path}")
                fetch.discard(source.id, rel_path)
                return None
    return path


# --- xlsx -----------------------------------------------------------------------


def _col(ref: str) -> str:
    return re.match(r"[A-Z]+", ref).group()


def _sheet_path(z: zipfile.ZipFile, sheet: str | None) -> str:
    """Archive path of the named worksheet (first sheet if None)."""
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    sheets = wb.find(_M + "sheets")
    el = sheets[0] if sheet is None else next((s for s in sheets if s.get("name") == sheet), None)
    if el is None:
        raise KeyError(f"sheet {sheet!r} not found")
    rid = el.get(_R + "id")
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = next(r.get("Target") for r in rels.iter(_PKG_REL + "Relationship") if r.get("Id") == rid)
    return target.lstrip("/") if target.startswith("/xl/") else "xl/" + target


def xlsx_rows(path: Path, sheet: str | None = None) -> Iterator[dict[str, str]]:
    """Yield each row as {column letter: text}. Streams the sheet, so big files are fine.

    Empty cells are simply absent (xlsx omits them), which is why columns are keyed by letter.
    """
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(_M + "si"):
                shared.append("".join(t.text or "" for t in si.iter(_M + "t")))
        with z.open(_sheet_path(z, sheet)) as f:
            for _, el in ET.iterparse(f):
                if el.tag != _M + "row":
                    continue
                row = {}
                for c in el.iter(_M + "c"):
                    v = c.find(_M + "v")
                    t = c.get("t")
                    if t == "s" and v is not None:
                        val = shared[int(v.text)]
                    elif t == "inlineStr":
                        val = "".join(x.text or "" for x in c.iter(_M + "t"))
                    else:
                        val = v.text if v is not None else ""
                    row[_col(c.get("r"))] = (val or "").strip()
                yield row
                el.clear()


def xlsx_records(path: Path, header_cell: str, sheet: str | None = None) -> Iterator[dict[str, str]]:
    """Yield rows as {header: text}. The header is the first row containing `header_cell`
    (title rows above it vary between releases, so no fixed row number)."""
    header = None
    for row in xlsx_rows(path, sheet):
        if header is None and header_cell in row.values():
            header = row
        elif header is not None:
            yield {name: row.get(col, "") for col, name in header.items()}


# --- ods ------------------------------------------------------------------------
_ODS_T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
_ODS_TXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
_ODS_O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
_ODS_REPEAT_MAX = 1000  # a repeated run longer than this is the sheet's empty tail


def _ods_letter(i: int) -> str:
    out = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        out = chr(65 + r) + out
    return out


def _ods_text(cell) -> str:
    """A cell's value: office:value for numbers (unformatted), else its paragraphs' text."""
    v = cell.get(_ODS_O + "value")
    if v is not None:
        return v
    parts = []
    for p in cell.iter(_ODS_TXT + "p"):
        parts.append("".join(p.itertext()))
    return "\n".join(parts)


def ods_sheets(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as z, z.open("content.xml") as f:
        return [el.get(_ODS_T + "name") for _, el in ET.iterparse(f, events=("start",)) if el.tag == _ODS_T + "table"]


def ods_rows(path: Path, sheet: str | None = None) -> Iterator[dict[str, str]]:
    """Yield each row of an OpenDocument spreadsheet as {column letter: text}, like xlsx_rows (empty cells absent).

    ODS is a zip with the sheets in content.xml; numbers come from office:value, so "1,234" formatting is not an
    issue. Repeated rows and cells (number-rows/columns-repeated) are expanded, except a long empty tail.
    """
    with zipfile.ZipFile(path) as z, z.open("content.xml") as f:
        in_sheet, found = False, False
        for ev, el in ET.iterparse(f, events=("start", "end")):
            if el.tag == _ODS_T + "table":
                if ev == "start":
                    in_sheet = sheet is None and not found or el.get(_ODS_T + "name") == sheet
                    found = found or in_sheet
                elif in_sheet:
                    return
                continue
            if not in_sheet or ev != "end" or el.tag != _ODS_T + "table-row":
                continue
            row, col = {}, 0
            for c in el:
                if c.tag not in (_ODS_T + "table-cell", _ODS_T + "covered-table-cell"):
                    continue
                n = int(c.get(_ODS_T + "number-columns-repeated", "1"))
                text = _ods_text(c).strip()
                if text:
                    for k in range(min(n, _ODS_REPEAT_MAX)):
                        row[_ods_letter(col + k)] = text
                col += n
            reps = int(el.get(_ODS_T + "number-rows-repeated", "1"))
            for _ in range(min(reps, _ODS_REPEAT_MAX) if row else 1):
                yield dict(row)
            el.clear()
        if sheet is not None and not found:
            raise KeyError(f"sheet {sheet!r} not found")


def ods_records(path: Path, header_cell: str, sheet: str | None = None) -> Iterator[dict[str, str]]:
    """Rows as {header: text}, the header being the first row containing `header_cell` (see xlsx_records)."""
    header = None
    for row in ods_rows(path, sheet):
        if header is None and header_cell in row.values():
            header = row
        elif header is not None:
            yield {name: row.get(col, "") for col, name in header.items()}


def num(text: str) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None
