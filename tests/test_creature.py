"""Tests for TaleSpire creature blueprint decoding and encoding."""

import pytest
from ts_encoding import TSCreature

# Blueprint v1 samples are from the 5e Database
#  https://talestavern.com/talespire-5e-creature-blueprint-database-2/

TEST_CASES = [
    pytest.param(
        {
            "url": "talespire://creature-blueprint"
                   "/AQAHQWJvbGV0aAFKbKpDJxNtSIiDNlZLt1zmAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWEMAAFhDAACIQQAA"
                   "iEEAACBBAAAgQgAAoEAAAKBAAACAvwAAgL8AAABAAAAAQAAAgEAAAIBAAAAAQAAAAEAAAIBAAACAQAAAAA==",
            "assert": {
                "name": "Aboleth",
                "flying_enabled": False,
                "morph_ids": [(None, "4a6caa43-2713-6d48-8883-36564bb75ce6")],
                "stats": {0: (216.0, 216.0), 8: (4.0, 4.0)}
            }
        },
        id="Aboleth from the 5e Database - bp(v1)"
    ),
    pytest.param(
        {
            "url": "talespire://creature-blueprint"
                   "/AQALV2F0ZXIgV2VpcmQBiP+KHsGG30W_tm3GProItwAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMZCAADGQ"
                   "gAAUEEAAFBBAAAAAAAAcEIAAEBAAABAQAAAQEAAAEBAAACAPwAAgD8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=",
            "assert": {
                "name": "Water Weird",
                "flying_enabled": False,
                "morph_ids": [(None, "88ff8a1e-c186-df45-bfb6-6dc63eba08b7")],
                "stats": {0: (99.0, 99.0), 8: (0.0, 0.0)}
            }
        },
        id="Water Weird from the 5e Database - bp(v1)"
    ),
    pytest.param(
        {
            "url": "talespire://creature-blueprint"
                   "/AgD_AQAAACMAYnI6MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwZjY2ZjQxMDABAAAAAIkMFyRfeChLqZlY6EwXNW0"
                   "ABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD2QgAA9kIAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAg"
                   "QQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAyEIAAEhDAAAA",
            "assert": {
                "name": "",
                "flying_enabled": False,
                "morph_ids": [(0, "890c1724-5f78-284b-a999-58e84c17356d")],
                "stats": {0: (123.0, 123.0), 8: (100.0, 200.0)}
            }
        },
        id="Orange Meeple Unnamed - bp(v2)"
    ),
    pytest.param(
        {
            "url": "talespire://creature-blueprint"
                   "/AgAKWWVsbG93IE1hbgEAAAAjAGJyOjAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMGZhNmY0MTAwAQAAAADS5CBwM3"
                   "vXRbkNwoZxgJ0UAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABEIAAEhCAAAgQQAAIEEAACBBAAAgQQAAI"
                   "EEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAAKBAAABwQQUAAaYlZoACj_5LujBOvpVTbAU=",
            "assert": {
                "name": "Yellow Man",
                "flying_enabled": True,
                "explicitly_hidden": False,
                "torch_enabled": True,
                "active_emote_ids": ["a6256680-028f-fe4b-ba30-4ebe95536c05"],
                "morph_ids": [(0, "d2e42070-337b-d745-b90d-c28671809d14")],
                "stats": {0: (33.0, 50.0), 8: (5.0, 15.0)}
            }
        },
        id="Yellow Meeple named, flying, torch, prone - bp(v2)"
    ),
    pytest.param(
        {
            "url": "talespire://creature-blueprint"
                   "/AgAKQWxsIE1lZXBsZQgAAAAjAGJyOjAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMGZmNmY0MTAwIwBicjowMDAwMDA"
                   "wMDAwMDAwMDAwMDAwMDAwMDBlZjZmNDEwMCMAYnI6MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDI3MDQxMDAjAGJy"
                   "OjAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA0NzA0MTAwIwBicjowMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDBlMjZmND"
                   "EwMCMAYnI6MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwZjY2ZjQxMDAjAGJyOjAwMDAwMDAwMDAwMDAwMDAwMDAwMDAw"
                   "MGY4NmY0MTAwIwBicjowMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDBmYTZmNDEwMAgAAAAAlalY9W4iP0SsV_AIAIGtP"
                   "AEAAAC0SjjafjeGSogeqBD+9u58AgAAADBr214IKEhFjFU2QS5z9IsDAAAAjj27+80lBEOtly0RMQkpHwQAAADbolu"
                   "04318RYHZE1DqSF1dBQAAAIkMFyRfeChLqZlY6EwXNW0GAAAAuZTaylP3y0+ziTodox+gkgcAAADS5CBwM3vXRbkNw"
                   "oZxgJ0UAwRBEARBEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAg"
                   "QQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAAA==",
            "assert": {
                "name": "All Meeple"
            }
        },
        id="All Meeples as Morphs - bp(v2)"
    ),
    pytest.param(
        {
            "url": "talespire://creature-blueprint/AwD_AQAAACEAOmExMjcxNGQ3MzU1NWE3NGY4MmQ3NGNhMWU3NWVkYmZkAQAAAA"
                   "DGusxSl7tiSo64iy_2RZZQAAgAAAAAAAAAPHjw4MGDBw8ePHgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIEEAACBBAAAgQQA"
                   "AIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAAaYlZoACj_5L"
                   "ujBOvpVTbAU=",
            "assert": {
                "name": "",
                "active_emote_ids": ["a6256680-028f-fe4b-ba30-4ebe95536c05"],
                "morph_ranges": [6.0] * 10,
            }
        },
        id="Prone False Hydra - bp(v3)"
    ),
    pytest.param(
        {
            "url": "talespire://creature-blueprint/AwALRG9vbWVkIFRyb2cBAAAAIQA6YTEyNzE0ZDczNTU1YTc0ZjgyZDc0Y2ExZTc"
                   "1ZWRiZmQBAAAAAJCd0qf8TvlJjLkCjpgkOCEABAAAAAAAAAA8ePDgwYMHDx48eAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgQ"
                   "QAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAAgQQAAIEEAACBBAAA"
                   "OpiVmgAKP_ku6ME6+lVNsBSQk4R_fo5ZOhLZ4rhRvtKBbjcxJgj58QaR0EwwyEO0OfLD6Bb3LSE+pDR4ChSV_N2to20fg+"
                   "ydClUUYq4wyoMXWVRdd8hzYSZJ01R3Wqq4ljbQwYTYsJUeqp35lPtez3Ef4PX0mK7RCkkz0ymTPLTRVGjneOcy6QLUUZYh"
                   "q2u3GTrYre1_WLkanZPLxXkmBVbk9c_Ib3IBHtEU5oQaHEyg1u3Sqjs30QZi0WMZ19hqxwDW17IPVkkKJuqBf5uqV14gst"
                   "xOoiZlJrlHoXx7eQzw=",
            "assert": {
                "version": 3,
                "name": "Doomed Trog",
                "active_emote_ids": [
                    "a6256680-028f-fe4b-ba30-4ebe95536c05",
                    "2424e11f-dfa3-964e-84b6-78ae146fb4a0",
                    "5b8dcc49-823e-7c41-a474-130c3210ed0e",
                    "7cb0fa05-bdcb-484f-a90d-1e0285257f37",
                    "6b68db47-e0fb-2742-9545-18ab8c32a0c5",
                    "d655175d-f21c-d849-9274-d51dd6aaae25",
                    "8db43061-362c-2547-aaa7-7e653ed7b3dc",
                    "47f83d7d-262b-b442-924c-f4ca64cf2d34",
                    "551a39de-39cc-ba40-b514-65886adaedc6",
                    "4eb62b7b-5fd6-2e46-a764-f2f15e498155",
                    "b93d73f2-1bdc-8047-b445-39a106871328",
                    "35bb74aa-8ecd-f441-98b4-58c675f61ab1",
                    "c035b5ec-83d5-9242-89ba-a05fe6ea95d7",
                    "882cb713-a889-9949-ae51-e85f1ede433c"
                ]
            }
        },
        id="Doomed Trog with all Status Effects - bp(v3)"
    )
]


def assert_data(data: dict, assert_dict: dict):
    """Assert that decoded creature data contains expected values."""
    for key, value in assert_dict.items():
        if key == "stats":
            for stat_index, stat_values in value.items():
                data_stat = data["stats"][stat_index]
                assert (data_stat["value"], data_stat["max"]) == stat_values
        else:
            assert data[key] == value


@pytest.mark.parametrize("input_data", TEST_CASES)
def test_decode(input_data):
    """Verify creature blueprint URLs decode into expected data."""
    # Test that various parameters decode as expected.
    bp = TSCreature()
    bp.decode_url(input_data["url"])
    assert_data(dict(bp.data), input_data["assert"])


@pytest.mark.parametrize("input_data", TEST_CASES)
def test_encode(input_data):
    """Verify creature blueprint data re-encodes to the original URL."""
    # Test that re-encoding the data results in the same URL
    bp = TSCreature()
    original_url = input_data["url"]
    bp.decode_url(original_url)
    new_url = bp.encode_url()
    assert new_url == original_url
