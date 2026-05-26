__version__ = "1.2.4"

from .exceptions import (
    SlabExceedsSizeLimit,
    BadSlabCode,
    UnsupportedSlabVersion,
    InvalidTaleSpireDirectory,
    InvalidAssetType
)

from .slab import TSSlab
from .creature_bp import TSCreature
from .assets import TSAssetLib
from .stat_names import TSStatsLink

_CORE_API = [
    "TSSlab",
    "TSCreature",
    "TSAssetLib",
    "TSStatsLink"
]

_EXCEPTIONS_API = [
    "SlabExceedsSizeLimit",
    "BadSlabCode",
    "UnsupportedSlabVersion",
    "InvalidTaleSpireDirectory",
    "InvalidAssetType",
]

__all__ = [
    _CORE_API
    + _EXCEPTIONS_API
]
