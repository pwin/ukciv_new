"""Writing RDF as N-Triples text for `so.holos.Store.load_text`.

Terms are passed around as strings: a CURIE (`ukv:area`) or full IRI is wrapped in angle brackets when
written; a literal is made with `lit()` and is already in N-Triples form. Blank nodes are `_:` labels, which
HOLOS renames on each load, so labels only need to be unique within one load.
"""

from __future__ import annotations

import itertools
import re
from decimal import Decimal

from . import config

_IRI_FORBIDDEN = re.compile(r'[\x00-\x20<>"{}|^`\\]')
_bnodes = itertools.count()


def expand(term: str) -> str:
    """A CURIE with a known prefix as a full IRI; anything else unchanged."""
    prefix, sep, local = term.partition(":")
    if sep and prefix in config.PREFIXES and not local.startswith("//"):
        return config.PREFIXES[prefix] + local
    return term


def iri(term: str) -> str:
    full = expand(term)
    if _IRI_FORBIDDEN.search(full):
        raise ValueError(f"not a valid IRI: {full!r}")
    return f"<{full}>"


def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")


def lit(value, datatype: str | None = None, lang: str | None = None) -> str:
    """A literal in N-Triples form. Python ints, bools and Decimals get their XSD datatype."""
    if datatype is None and lang is None:
        if isinstance(value, bool):
            datatype, value = "xsd:boolean", str(value).lower()
        elif isinstance(value, int):
            datatype = "xsd:integer"
        elif isinstance(value, Decimal):
            datatype = "xsd:decimal"
    text = f'"{_escape(str(value))}"'
    if lang:
        return f"{text}@{lang}"
    if datatype and expand(datatype) != config.PREFIXES["xsd"] + "string":
        return f"{text}^^{iri(datatype)}"
    return text


def term(x: str) -> str:
    """A term as written: literals and blank nodes as they are, CURIEs and IRIs in angle brackets."""
    if x.startswith(('"', "_:", "<")):
        return x
    return iri(x)


def bnode() -> str:
    return f"_:b{next(_bnodes)}"


class Graph:
    """N-Triples lines for one named graph."""

    def __init__(self, name: str):
        self.name = expand(name)
        self.lines: list[str] = []

    def add(self, s: str, p: str, o: str) -> None:
        self.lines.append(f"{term(s)} {term(p)} {term(o)} .")

    def add_list(self, items: list[str]) -> str:
        """An RDF list of `items`; returns its head."""
        if not items:
            return "rdf:nil"
        nodes = [bnode() for _ in items]
        for i, (node, item) in enumerate(zip(nodes, items)):
            self.add(node, "rdf:first", item)
            self.add(node, "rdf:rest", nodes[i + 1] if i + 1 < len(nodes) else "rdf:nil")
        return nodes[0]

    def text(self) -> str:
        return "\n".join(self.lines) + "\n"

    def __len__(self) -> int:
        return len(self.lines)


# A missing value: present, typed, and never 0 (revised_proposal.md, section 6.3).
UNDEFINED = lit("", "cube:Undefined")
