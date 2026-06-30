"""Miscellaneous package metadata tests."""

from pathlib import Path

import tomllib
import ts_encoding


def test_version_matches_pyproject():
    """Sanity check to make sure we update the version in both places before releasing."""
    pyproject = Path(__file__).parent.parent / "pyproject.toml"

    with pyproject.open("rb") as f:
        data = tomllib.load(f)

    assert ts_encoding.__version__ == data["project"]["version"]
