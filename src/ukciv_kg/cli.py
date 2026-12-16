"""The `ukciv-kg` command."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import config, oracle, vendor


def _vendor_fetch(args: argparse.Namespace) -> int:
    record = vendor.fetch(Path(args.source) if args.source else None)
    print(f"vendored {len(record)} files into {vendor.TARGET_DIR.relative_to(config.ROOT)}")
    return 0


def _vendor_verify(args: argparse.Namespace) -> int:
    problems = vendor.verify()
    for p in problems:
        print(p)
    print("vendor/ukciv matches the pin" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def _oracle(args: argparse.Namespace) -> int:
    if args.check:
        stale = oracle.check()
        for name in stale:
            print(f"out of date: {name}")
        print("fixtures match the vendored site data" if not stale else "run `ukciv-kg oracle` to rebuild")
        return 1 if stale else 0
    written = oracle.write()
    print(f"wrote {len(written)} fixture files to {oracle.OUT_DIR.relative_to(config.ROOT)}")
    return 0


def _status(args: argparse.Namespace) -> int:
    pin = vendor.load_pin()
    print(f"namespace:       {config.BASE}  (placeholder until decision 1)")
    print(f"completed phase: {config.COMPLETED_PHASE}")
    print(f"site code pin:   {pin['name']} sha256 {pin['sha256'][:12]}... retrieved {pin['retrieved']}")
    problems = vendor.verify()
    print(f"vendored code:   {'ok' if not problems else f'{len(problems)} problem(s)'}")
    print(f"store:           {'present' if config.STORE_DIR.exists() else 'not built'} ({config.STORE_DIR.relative_to(config.ROOT)})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ukciv-kg", description="Build and check the ukciv knowledge graph.")
    sub = parser.add_subparsers(dest="command", required=True)

    v = sub.add_parser("vendor", help="the site's code at a pinned version").add_subparsers(dest="action", required=True)
    vf = v.add_parser("fetch", help="download (or copy) the pinned archive, check it and extract it")
    vf.add_argument("--from", dest="source", metavar="ZIP", help="use a local copy of the archive")
    vf.set_defaults(run=_vendor_fetch)
    v.add_parser("verify", help="check vendor/ukciv against the pin and its file record").set_defaults(run=_vendor_verify)

    o = sub.add_parser("oracle", help="rebuild the expected answers from the vendored site data")
    o.add_argument("--check", action="store_true", help="only report fixtures that are out of date")
    o.set_defaults(run=_oracle)

    sub.add_parser("status", help="show the project's state").set_defaults(run=_status)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
