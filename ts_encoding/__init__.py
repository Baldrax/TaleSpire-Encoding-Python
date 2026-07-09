"""Public package interface for TaleSpire encoding helpers."""
# ruff: noqa: F401

__version__ = "1.3.0"

from .assets import TSAssetLib
from .creature_bp import TSCreature
from .exceptions import (
    BadSlabCode,
    InvalidAssetType,
    InvalidTaleSpireDirectory,
    SlabExceedsSizeLimit,
    UnsupportedCreatureBlueprintVersion,
    UnsupportedSlabVersion,
)
from .slab import TSSlab
from .stat_names import TSStatsLink

_CORE_API = [
    "TSSlab",
    "TSCreature",
    "TSAssetLib",
    "TSStatsLink"
]

_EXCEPTIONS_API = [
    "UnsupportedCreatureBlueprintVersion",
    "SlabExceedsSizeLimit",
    "BadSlabCode",
    "UnsupportedSlabVersion",
    "InvalidTaleSpireDirectory",
    "InvalidAssetType",
]

__all__ = _CORE_API + _EXCEPTIONS_API
