"""Tests for TaleSpire stat-name link decoding and encoding."""

import pytest
from ts_encoding import TSStatsLink

TEST_CASES = [
    pytest.param(
        {
            "url": "talespire://stat-names/AQAIBENvb2wEU3RhdAVOYW1lcwRUaGF0A0NhbgJCZQZDb3BpZWQDTm93",
            "assert": {
                "names": ["Cool", "Stat", "Names", "That", "Can", "Be", "Copied", "Now"],
                "num_stats": 8,
                "version": 1
            }
        },
        id="Example Link from BouncyRock"
    ),
    pytest.param(
        {
            "url": "talespire://stat-names/AQAIAAAAAAAAAAA=",
            "assert": {
                "names": ["", "", "", "", "", "", "", ""],
                "num_stats": 8,
                "version": 1
            }
        },
        id="Empty Stats Copied from TS"
    ),
    pytest.param(
        {
            "url": "talespire://stat-names/AQAIBlN0YXQgMQZTdGF0IDIGU3RhdCAzBlN0YXQgNAZTdGF0IDUGU3RhdCA2BlN0YXQgNwZTdGF0IDg=",
            "assert": {
                "names": ["Stat 1", "Stat 2", "Stat 3", "Stat 4", "Stat 5", "Stat 6", "Stat 7", "Stat 8"],
                "num_stats": 8,
                "version": 1
            }
        },
        id="Default Stats Copied from TS"
    ),
    pytest.param(
        {
            "url": "talespire://stat-names/AQACBE9ubHkDVHdv",
            "assert": {
                "names": ["Only", "Two"],
                "num_stats": 2,
                "version": 1
            }
        },
        id="Example with only 2 stats"
    ),
    pytest.param(
        {
            "url": "talespire://stat-names/AQAIBUVpZ2h0_wVTdGF0c_8DQnV0_wRTb21lBUJsYW5r",
            "assert": {
                "names": ["Eight", None, "Stats", None, "But", None, "Some", "Blank"],
                "num_stats": 8,
                "version": 1
            }
        },
        id="Example Null Stats"
    ),
]


def assert_data(data: dict, assert_dict: dict):
    """Assert that decoded stat-name data contains expected values."""
    for key, value in assert_dict.items():
        assert data[key] == value


@pytest.mark.parametrize("input_data", TEST_CASES)
def test_decode(input_data):
    """Verify stat-name URLs decode into expected data."""
    # Test that various parameters decode as expected.
    stat = TSStatsLink()
    stat.decode_url(input_data["url"])
    assert_data(stat.data, input_data["assert"])


@pytest.mark.parametrize("input_data", TEST_CASES)
def test_encode(input_data):
    """Verify stat-name data re-encodes to the original URL."""
    # Test that re-encoding the data results in the same URL
    stat = TSStatsLink()
    original_url = input_data["url"]
    stat.decode_url(original_url)
    new_url = stat.encode_url()
    assert new_url == original_url
