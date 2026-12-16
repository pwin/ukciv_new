# Vendored: the ukciv site's code

`ukciv/` holds part of `ukciv-source.zip` from <https://christiandwood.com/experiments/ukciv/>, a UK port
of Andrej Karpathy's usaciv. It's extracted unchanged at the version pinned in `ukciv.pin.json`:

- `LICENSE`, `README.md`, `pyproject.toml`
- `docs/`
- `pipeline/`, without the archived US code
- `web/data/`, the built data the map loads, which serves as the oracle for the acceptance tests.

`ukciv.files.json` records every extracted file's sha256. `uv run ukciv-kg vendor verify` checks the tree
against it, and the test suite runs that check too. Don't edit files here. To move to a newer archive,
review what changed, update the pin, and run `uv run ukciv-kg vendor fetch`.

**Licence.** The code is MIT (`ukciv/LICENSE`). The figures in `ukciv/web/data` come from public sources
under their own licences, which are listed in `ukciv/web/data/sources.json`. Most are under the Open
Government Licence v3.0. The NSTA data is for non-commercial use only, and the CAA's statistics may not be
sold on.
