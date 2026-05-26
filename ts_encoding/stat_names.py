"""
Encoding Schemes for TaleSpire Stat Names
The url scheme is documented here:
https://talespire.com/url-scheme
"""
from __future__ import annotations

import base64

from ts_encoding.common import TSCodingBase

DEFAULT_STAT_VERSION = 1 # This is the default version of new stats being created.
STAT_VERSIONS = [1] # List of supported versions

class TSStat(TSCodingBase):
    """Class to Encode and Decode TaleSpire Stat Name Links."""

    def _init_data(self) -> None:
        """
        Initializes the stat data to a default state.
        """
        self.data = {
            "version": DEFAULT_STAT_VERSION,
            "num_stats": 0,
            "names": []
        }

    def decode_url(self, url: str) -> None:
        """
        Decode a Stat URL into the `data` attribute.

        Args:
            url: The Stat URL as copied from a TaleSpire Board.
        """
        # Extract just the code from the URL, this is the last element after splitting via "/"
        # Then replace "_" with "/" after extracting the code.
        #  This was likely done so the URL could be formed properly, the encoded string may contain "/" characters
        #  which are swapped to "_" characters which must not be used by base64 encoding.
        #  So they need to be swapped back.
        self._code = url.split("/")[-1].replace("_", "/")  # The code is stored if needed later.
        self._decode()

    def _decode_steps(self) -> None:
        """
        The steps to decode the data.
        Each step is broken down to a single line or method for ease of debugging and updating the schema.
        After this is run the entire blueprint should be decoded and stored in `self.data`.
        """
        self._version = self._unpack_u16()  # Unpack the version of the blueprint so we know which schema to use.
        self.data["version"] = self._version
        self.data["num_stats"] = self._unpack_u8()
        self._decode_names()

    def _decode_names(self) -> None:
        num_stats = self.data["num_stats"]
        stat_names = []
        for n in range(num_stats):
            num_bytes = self._unpack_u8()
            if num_bytes == 255:  # if the value is 255 that means the name has not been manually set, skip decoding.
                name = None
            else:
                # Set the extracted name.
                name = self._unpack_utf8(num_bytes).decode()
            stat_names.append(name)

        self.data["names"] = stat_names

    def _encode_steps(self) -> None:
        """
        The steps to encode the data.
        Each step is broken down to a single line or method for ease of debugging and updating the schema.
        After this is run the entire blueprint should be encoded and stored in `self.binary_data`.
        """
        version = self.data["version"]

        self._pack_u16(version)
        self._pack_u8(self.data["num_stats"])
        self._encode_names()

    def _encode_names(self) -> None:
        """Encodes the stat names and packs them into the binary data."""
        stat_names = self.data["names"]

        for n in range(self.data["num_stats"]):
            name = stat_names[n]
            if name is None or name == "":
                self._pack_u8(255)
                return

            encoded_name = name.encode("utf-8")
            self._pack_u8(len(encoded_name))
            self._binary_data.extend(encoded_name)

    def encode_url(self, match_input_version: bool = True, force_encode_version: int | None = None) -> str:
        """
        Encode the data to a TaleSpire Stat Name URL.

        Args:
            match_input_version: Stat version will match the version set in `data`
                If set to False it will use the latest stat version.
            force_encode_version: Force the stat to be in a specific version (1).

        Returns:
            str: The Stat Name URL.
        """
        if force_encode_version:
            self._encode_version = force_encode_version
        elif match_input_version:
            self._encode_version = self._version
        self._encode(do_b64encode=False)
        encoded_data = base64.b64encode(bytes(self._binary_data)).decode().replace("/", "_")
        url = f"talespire://stat-names/{encoded_data}"
        return url
