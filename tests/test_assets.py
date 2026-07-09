"""Tests for loading TaleSpire asset indexes and asset metadata."""

import pytest

from collections.abc import Mapping
from tests.conftest import find_talespire_path
from ts_encoding import assets, TSAssetLib


class ANY_VALUE:
    """Sentinel meaning: key must exist, value does not matter."""
    pass


# These tests should ensure that the index.json data stays consistent.
TEST_CASES = [
    pytest.param(
        {
            "uuid": "01c3a210-94fb-449f-8c47-993eda3e7126",
            "assert": {
                "Id": "01c3a210-94fb-449f-8c47-993eda3e7126",
                "Name": "Grass - Lush",
                "ColliderBoundsBound": {"m_Center": {"x": 1.0, "y": 0.25, "z": 1.0},
                                        "m_Extent": {"x": 1.0, "y": 0.25, "z": 1.0}},
                "Icon": {
                    "Region": {
                        "width": 128.0,
                        "height": 128.0
                    }
                }
            }
        },
        id="Tile: Grass - Lush"
    ),
    pytest.param(
        {
            "uuid": "a990c316-75dd-45dc-9cc3-cfb8bde0a9ff",
            "assert": {
                "Id": "a990c316-75dd-45dc-9cc3-cfb8bde0a9ff",
                "Name": "Castle Ruins Rockpile",
                "IsDeprecated": ANY_VALUE,
                "GroupTag": ANY_VALUE,
                "Tags": ANY_VALUE,
                "Folder": ANY_VALUE,
                "Assets": ANY_VALUE,
                "IsInteractable": ANY_VALUE,
                "ColliderBoundsBound": {
                    "m_Center": {
                        "x": ANY_VALUE,
                        "y": ANY_VALUE,
                        "z": ANY_VALUE
                    },
                    "m_Extent": {
                        "x": ANY_VALUE,
                        "y": ANY_VALUE,
                        "z": ANY_VALUE
                    }
                },
                "Icon": {
                    "AtlasIndex": ANY_VALUE,
                    "Region": {
                        "serializedVersion": ANY_VALUE,
                        "x": ANY_VALUE,
                        "y": ANY_VALUE,
                        "width": 128.0,
                        "height": 128.0
                    }
                }
            }
        },
        id="Prop: Castle Ruins Rockpile"
    )
]

LIBRARY = None


@pytest.fixture(scope="session")
def talespire_path():
    """Provide a local TaleSpire install path or skip asset tests."""
    path = find_talespire_path()

    if not path:
        pytest.skip("TaleSpire install not found")

    return path


def test_index_loading(talespire_path):
    """Verify that discovered TaleSpire asset index paths exist."""
    index_paths = assets.get_asset_index_paths(talespire_path)

    passed = True

    for path in index_paths:
        if passed:
            passed = path.exists()

    assert passed

def test_library_load(talespire_path):
    """Verify that the asset library can load from a TaleSpire install."""
    global LIBRARY
    LIBRARY = TSAssetLib(talespire_path)

    assert LIBRARY is not None


def assert_dict_subset(expected: Mapping, actual: Mapping, path: str = "") -> None:
    """
    Assert that every key/value in expected exists in actual.

    Nested dictionaries are checked recursively.
    Extra keys in actual are ignored.
    """
    for key, expected_value in expected.items():
        current_path = f"{path}.{key}" if path else str(key)

        assert key in actual, f"Missing key: {current_path}"

        actual_value = actual[key]

        if expected_value is ANY_VALUE:
            continue

        if isinstance(expected_value, Mapping):
            assert isinstance(actual_value, Mapping), (
                f"Expected dict at {current_path}, "
                f"got {type(actual_value).__name__}"
            )
            assert_dict_subset(expected_value, actual_value, current_path)
        else:
            assert actual_value == expected_value, (
                f"Mismatch at {current_path}: "
                f"expected {expected_value!r}, got {actual_value!r}"
            )


@pytest.mark.parametrize("input_data", TEST_CASES)
def test_asset_dict(input_data):
    """Verify expected asset metadata is present for known asset UUIDs."""
    global LIBRARY
    if LIBRARY is None:
        pytest.skip("Library not loaded")
    assert_dict_subset(input_data["assert"], LIBRARY.asset(input_data["uuid"]).asset_dict)
