# Contributing

Thanks for helping improve `talespire-encoding`. This project is intentionally
small: most changes should keep the public API simple, preserve round-trip
encoding behavior, and add tests that show the TaleSpire data still decodes and
re-encodes correctly.

## Project Layout

- `ts_encoding/` contains the package code.
- `ts_encoding/common.py` has the shared binary packing and unpacking helpers.
- `ts_encoding/slab.py` implements slab decode and encode support.
- `ts_encoding/creature_bp.py` implements creature blueprint URL support.
- `ts_encoding/stat_names.py` implements stat-name URL support.
- `ts_encoding/assets.py` reads TaleSpire asset indexes from a local install.
- `tests/` contains pytest coverage for round trips and asset loading.
- `.github/workflows/` contains TestPyPI and PyPI publishing workflows.

## Setup

Create and activate a virtual environment, then install the package with
development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e .[dev]
```

The only development dependency currently declared by the project is `pytest`.

## Running Tests

Run all tests:

```bash
python -m pytest
```

Run one test file:

```bash
python -m pytest tests/test_slab.py
```

Asset tests need a TaleSpire installation. The test helper checks common Steam
locations on Windows, Linux, and macOS. You can also set `TALESPIRE_PATH` to the
base TaleSpire install directory:

```bash
set TALESPIRE_PATH=C:\Program Files (x86)\Steam\steamapps\common\TaleSpire
python -m pytest tests/test_assets.py
```

On PowerShell:

```powershell
$env:TALESPIRE_PATH = "C:\Program Files (x86)\Steam\steamapps\common\TaleSpire"
python -m pytest tests/test_assets.py
```

If TaleSpire is not found, the asset tests are skipped.

## Data Model Notes

The public classes store decoded values in a mutable `data` dictionary:

- `TSSlab.data` contains slab metadata and layout instance transforms.
- `TSCreature.data` contains blueprint metadata, morph IDs, scale values, stats,
  state flags, slot overrides, and active emotes.
- `TSStatsLink.data` contains stat-name version, count, and names.

Keep field names stable unless a breaking change is intentional. Existing users
may be reading or writing these dictionaries directly.

## Encoding Guidelines

- Preserve round-trip behavior for known valid inputs.
- Prefer adding focused helpers to `TSCodingBase` when multiple encoders need the
  same binary operation.
- Keep byte order little-endian unless a TaleSpire format explicitly uses a
  different layout.
- Add tests with real or minimal TaleSpire sample strings whenever a schema field
  changes.
- For slab support, keep the default version aligned with `DEFAULT_SLAB_VERSION`.
- For creature blueprints, remember that newly-created blueprints default to v1
  because creating v2 blueprints requires content-pack data.

## Releases

Before releasing:

1. Update the version in `pyproject.toml`.
2. Update `ts_encoding/__init__.py` to the same version.
3. Run `python -m pytest`.
4. Optionally run the TestPyPI workflow manually.
5. Publish a GitHub release to trigger the PyPI workflow.

`tests/test_misc.py` checks that the package version and project version stay in
sync.