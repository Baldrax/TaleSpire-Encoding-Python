"""
Encoding Schemes for TaleSpire Blueprints
The blueprint url scheme is documented here:
https://talespire.com/url-scheme
"""
from __future__ import annotations

import struct
from typing import TypeAlias, TypedDict

from ts_encoding.common import TSCodingBase
from ts_encoding.exceptions import UnsupportedCreatureBlueprintVersion

# The reason the DEFAULT_BP_VERSION is 1 instead of 3 is, it is not currently possible to create a v2 or v3 blueprint
# outside TaleSpire. It requires a Content Pack UUID which is not readily available outside TaleSpire.
# v1 does not require the Content Pack UUID but only supports stock minis, nothing from external repositories.
DEFAULT_BP_VERSION = 1 # This is the default version of new Blueprints being created.
BP_VERSIONS = [1, 2, 3] # List of supported versions


class CreatureStat(TypedDict):
    """TypedDict for CreatureStat"""
    value: float
    max: float


class SlotOverride(TypedDict):
    """TypedDict for SlotOverride"""
    id: str
    index: int


MorphId: TypeAlias = tuple[int | None, str]


class CreatureData(TypedDict):
    """TypedDict for CreatureData"""
    version: int
    name: str
    content_packs: list[str]
    morph_ids: list[MorphId]
    active_morph_index: int
    morph_scales: list[float]
    morph_ranges: list[float]
    reserved0: list[int] | tuple[int, ...]
    reserved1: list[int] | tuple[int, ...]
    stats: list[CreatureStat]
    torch_enabled: bool
    explicitly_hidden: bool
    flying_enabled: bool
    slot_overrides: list[SlotOverride]
    active_emote_ids: list[str]


class TSCreature(TSCodingBase):
    """
    Decode and encode TaleSpire creature blueprint URLs.

    Decoded blueprint data is stored in ``data`` using plain Python values so
    callers can inspect or modify it before encoding a new URL.
    """
    data: CreatureData

    def _init_data(self) -> None:
        """
        Initializes the blueprint data to a default state.
        """
        self.data = {
            "version": DEFAULT_BP_VERSION,
            "name": "",
            "content_packs": [],
            "morph_ids": [],
            "active_morph_index": 0,
            "morph_scales": [1.0] * 10,
            "morph_ranges": [6.0] * 10,
            "reserved0": [0] * 8,
            "reserved1": [0] * 3,
            "stats": [{"max": 0, "value": 0} for _ in range(9)],
            "torch_enabled": False,
            "explicitly_hidden": False,
            "flying_enabled": False,
            "slot_overrides": [],
            "active_emote_ids": [],
        }

    def decode_url(self, url: str) -> None:
        """
        Decode a Creature Blueprint URL into the `data` attribute.

        Args:
            url: The Creature Blueprint URL as copied from a TaleSpire Creature.
        """
        self._code_from_url(url)
        self._decode()

    def _decode_steps(self) -> None:
        """
        The steps to decode the data.
        Each step is broken down to a single line or method for ease of debugging and updating the schema.
        After this is run the entire blueprint should be decoded and stored in `self.data`.
        """
        self._decode_version()
        self._decode_name()
        self._decode_content_packs()
        self._decode_morph_ids()
        self.data["active_morph_index"] = self._unpack_u8()  # Unpack and store the active morph index.
        self._decode_morph_scales()
        self._decode_morph_ranges()
        self._decode_reserved()
        self._decode_stats()
        self._decode_torch_hide_fly()
        self._decode_slot_overrides()
        self._decode_active_emote_ids()

    def _decode_version(self) -> None:
        """Unpack and validate the blueprint version."""
        self._version = self._unpack_u16()  # Unpack the version of the blueprint so we know which schema to use.
        if self._version not in BP_VERSIONS:
            raise UnsupportedCreatureBlueprintVersion(
                f"Version ({self._version}) is not supported, "
                f"valid blueprint versions are [{', '.join(str(x) for x in BP_VERSIONS)}]"
            )
        self.data["version"] = self._version

    def _decode_name(self) -> None:
        """
        Decode the optional custom creature name into ``data["name"]``.

        TaleSpire stores a byte value of 255 when the creature has no custom
        name. Any encoded name longer than the known limit raises ValueError.
        """
        num_bytes = self._unpack_u8()
        if num_bytes == 255:  # if the value is 255 that means the name has not been manually set, skip decoding.
            return
        elif num_bytes > 150:  # the name must be less than 150 characters.
            raise ValueError("number-of-stats exceeds 150")

        # Set the extracted name.
        self.data["name"] = self._unpack_utf8(num_bytes).decode()

    def _decode_content_packs(self) -> None:
        """
        Decode v2 content-pack URIs into ``data["content_packs"]``.

        Version 1 blueprints do not include content-pack data and are left
        unchanged.
        """
        if self._version < 2:  # This is only implemented in v2+ of the schema.
            return

        num_content_packs = self._unpack_i32()  # Get the number of content packs present.

        content_pack_uris = []
        for _ in range(num_content_packs):
            byte_count = self._unpack_u16()
            uri = self._unpack_utf8(byte_count).decode()
            content_pack_uris.append(uri)

        # Set the extracted content_packs
        self.data["content_packs"] = content_pack_uris

    def _decode_morph_ids(self) -> None:
        """
        Decode morph IDs and optional content-pack indexes.

        There is always at least one morph ID: the active creature appearance.
        """
        num_morph_ids = self._unpack_u8()  # Get the number of Morph IDs, there should be at least 1.
        content_pack_index = None
        morph_ids = []
        for _ in range(num_morph_ids):
            if self._version > 1:  # Content pack index os only in v2+ of the schema.
                content_pack_index = self._unpack_i32()
            morph_id = self._unpack_uuid()
            morph_ids.append((content_pack_index, morph_id))

        # Set the extracted morph_ids
        self.data["morph_ids"] = morph_ids

    def _decode_morph_scales(self) -> None:
        """
        Decode packed morph scales into ``data["morph_scales"]``.

        TaleSpire stores up to ten scales as 6-bit values inside one u64.
        """
        # Parse the packed-morph-scales (u64)
        packed_morph_scales = self._unpack_u64()

        morph_scales = []
        for n in range(10):  # Up to 10 morphs
            # Extract the nth 6-bit segment
            scale_bits = (packed_morph_scales >> (n * 6)) & 0b111111  # Mask 6 bits
            # Scale the value
            scale = scale_bits / 4
            morph_scales.append(scale)

        # Set the extracted scales
        self.data["morph_scales"] = morph_scales

    def _decode_morph_ranges(self) -> None:
        """
        Supported in BP version 3+
        Decode packed morph ranges into ``data["morph_ranges"]``.

        TaleSpire stores up to ten ranges in a 12 byte bit-packed value.
        """
        if self._version < 3:
            return

        packed_morph_ranges = self._input_data[self._offset:self._offset + 12]
        self._offset += 12

        packed_ranges = int.from_bytes(packed_morph_ranges, byteorder="little")

        morph_ranges = []
        for n in range(10):  # Up to 10 morphs
            # Extract the nth 9-bit segment
            range_bits = (packed_ranges >> (9 * n)) & 0b111111111  # Mask 9 bits
            # Scale the value
            morph_ranges.append(range_bits / 10.0)

        self.data["morph_ranges"] = morph_ranges

    def _decode_reserved(self) -> None:
        """
        Decode reserved creature fields that are currently preserved as-is.

        Their meaning is not known, but retaining them allows round-tripping
        blueprints without discarding data.
        """
        reserved0 = struct.unpack_from("<8H", self._input_data, self._offset)  # Unpack 8 u16 values
        self._offset += 16
        # Store the u16 values in "reserved0" of the data
        self.data["reserved0"] = reserved0

        reserved1 = struct.unpack_from("<3B", self._input_data, self._offset)  # Unpack 3 u8 values
        self._offset += 3
        # Store the u16 values in "reserved0" of the data
        self.data["reserved1"] = reserved1

    def _decode_stats(self) -> None:
        """
        Decodes the stats of the creature.
        The first value is the "hp" of the creature.
        The 8 additional values are as depicted in the campaign.
        """
        stats = []
        for _ in range(9):  # HP plus 8 assignable stats.
            value, v_max = self._unpack_stat()
            stats.append({"value": value, "max": v_max})  # Each stat has a value and a max value.

        # Set the extracted stats
        self.data["stats"] = stats

    def _decode_torch_hide_fly(self) -> None:
        """
        Decode the bits for the torch, hide, and fly states.
        These are stored in a single byte (u8) where each bit represents a specific state.
        """
        state = self._unpack_u8()  # Extract the byte
        self.data["torch_enabled"] = bool(state & 0b00000001)  # Mask for bit 0
        self.data["explicitly_hidden"] = bool(state & 0b00000010)  # Mask for bit 1
        self.data["flying_enabled"] = bool(state & 0b00000100)  # Mask for bit 2
        # There are 5 more bits (3-7) that are not used.

    def _decode_slot_overrides(self) -> None:
        """
        Decode the Emote Slot Overrides.
        These appear to be unused? Perhaps a placeholder for custom emotes in the future?

        So far I've not encountered a blueprint that contains these. - Baldrax
        """
        num_overrides = self._unpack_u8()
        if num_overrides > 16:  # These are limited to 16
            raise ValueError("number-of-emote-slot-overrides exceeds 16")

        slot_overrides = []
        for _ in range(num_overrides):
            slot_id = self._unpack_uuid()  # UUID of the slot
            slot_index = self._unpack_u16()  # Index of the slot
            # Until we figure out what these do they are just being stored in a dictionary
            slot_overrides.append({"id": slot_id, "index": slot_index})

        # Set the extracted slot overrides.
        self.data["slot_overrides"] = slot_overrides

    def _decode_active_emote_ids(self) -> None:
        """
        Decode active emote IDs into ``data["active_emote_ids"]``.

        These store persistent emote states; currently observed data appears
        to represent the knockdown/prone emote.
        """
        num_active_emotes = self._unpack_u8()  # The number of active emotes.
        active_emote_ids = []
        for _ in range(num_active_emotes):
            emote_id = self._unpack_uuid()  # The emote is identified by a UUID
            active_emote_ids.append(emote_id)

        # Set the active emote ids
        self.data["active_emote_ids"] = active_emote_ids

    def _unpack_stat(self) -> tuple[float, float]:
        """
        Unpacks a stat, this is stored as two 32-bit floats.

        Returns:
            tuple: A tuple containing two floats ( Value, Max Value )
        """
        value, v_max = struct.unpack_from("<ff", self._input_data, self._offset)
        self._offset += 8
        return value, v_max

    def _encode_steps(self) -> None:
        """
        The steps to encode the data.
        Each step is broken down to a single line or method for ease of debugging and updating the schema.
        After this is run the entire blueprint should be encoded and stored in `self.binary_data`.
        """
        version = self.data["version"]

        self._pack_u16(version)
        self._encode_name()
        self._encode_content_packs()
        self._encode_morph_ids()
        self._pack_u8(self.data["active_morph_index"])
        self._encode_morph_scales()
        self._encode_morph_ranges()
        self._encode_reserved()
        self._encode_stats()
        self._encode_torch_hide_fly()
        self._encode_slot_overrides()
        self._encode_active_emote_ids()

    def encode_url(self, match_input_version: bool = True, force_encode_version: int | None = None) -> str:
        """
        Encode the data to a TaleSpire Creature Blueprint URL.

        Args:
            match_input_version: Blueprint version will match the version set in `data`
                If set to False it will use the latest blueprint version.
            force_encode_version: Force the bluprint to be in a specific version (1 or 2).

        Returns:
            str: The Creature Blueprint URL.
        """
        return self._encode_to_url(
            "creature-blueprint",
            match_input_version=match_input_version,
            force_encode_version=force_encode_version)

    def _encode_name(self) -> None:
        """Encode the optional creature name and append it to the binary data."""
        name = self.data["name"]

        if name is None or name == "":
            self._pack_u8(255)
            return

        encoded_name = name.encode("utf-8")
        self._pack_u8(len(encoded_name))
        self._output_data.extend(encoded_name)

    def _encode_content_packs(self) -> None:
        """Encode v2 content-pack URIs and append them to the binary data."""
        if self._encode_version < 2:
            return

        content_pack_uris = self.data["content_packs"]
        self._pack_i32(len(content_pack_uris))

        for uri in content_pack_uris:
            encoded_uri = uri.encode("utf-8")

            if len(encoded_uri) > 65535:
                raise ValueError(f"URI exceeds 65535 bytes: {uri}")

            self._pack_u16(len(encoded_uri))
            self._output_data.extend(encoded_uri)

    def _encode_morph_ids(self) -> None:
        """Encode morph IDs and optional content-pack indexes."""
        morph_ids = self.data["morph_ids"]
        self._pack_u8(len(morph_ids))
        for content_pack_index, morph_id in morph_ids:
            if self._encode_version > 1:
                self._pack_i32(content_pack_index)
            self._pack_uuid(morph_id)

    def _encode_morph_scales(self) -> None:
        """Pack up to ten morph scales into a single u64."""
        packed_morph_scales = 0
        for i, scale in enumerate(self.data["morph_scales"]):
            scale_bits = int(scale * 4) & 0b111111
            packed_morph_scales |= (scale_bits << (i * 6))
        self._output_data.extend(struct.pack("<Q", packed_morph_scales))

    def _encode_morph_ranges(self) -> None:
        """Pack up to ten morph scales into a 12 byte bit-packed value."""
        if self._version < 3:
            return
        packed_morph_ranges = 0
        for i, range_value in enumerate(self.data["morph_ranges"]):
            print(f"{i} - encoding: {range_value}")
            range_bits = int(range_value * 10) & 0b111111111
            packed_morph_ranges |= (range_bits << (i * 9))
        self._output_data.extend(packed_morph_ranges.to_bytes(12, "little"))

    def _encode_reserved(self) -> None:
        """Pack preserved reserved values back into the binary data."""
        reserved = self.data["reserved0"] + self.data["reserved1"]
        self._output_data.extend(struct.pack("<8H3B", *reserved))

    def _encode_stats(self) -> None:
        """Pack all creature stat value and max pairs."""
        for stat in self.data["stats"]:
            self._pack_stat((stat["value"], stat["max"]))

    def _encode_torch_hide_fly(self) -> None:
        """Encodes and packs the Torch, Hide, and Fly states into the binary data."""
        state = (
                (1 if self.data["torch_enabled"] else 0) |
                (2 if self.data["explicitly_hidden"] else 0) |
                (4 if self.data["flying_enabled"] else 0)
        )
        self._pack_u8(state)

    def _encode_slot_overrides(self) -> None:
        """Pack emote slot override IDs and indexes."""
        slot_overrides = self.data["slot_overrides"]
        self._pack_u8(len(slot_overrides))
        for slot in slot_overrides:
            self._pack_uuid(slot["id"])
            self._pack_u16(slot["index"])

    def _encode_active_emote_ids(self) -> None:
        """Pack active emote IDs into the binary data."""
        active_emote_ids = self.data["active_emote_ids"]
        self._pack_u8(len(active_emote_ids))
        for emote_id in active_emote_ids:
            self._pack_uuid(emote_id)

    def _pack_stat(self, stat_tuple: tuple[float, float]) -> None:
        """
        Packs a stat, as two 32-bit floats.

        Args:
            stat_tuple: A tuple containing two floats ( Value, Max Value )
        """
        value, v_max = stat_tuple
        self._output_data.extend(struct.pack("<ff", value, v_max))
