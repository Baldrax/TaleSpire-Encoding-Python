"""
Base TS Encoding classes and functions for use in the specific encoders.

URL Schemes are documented here:
https://talespire.com/url-scheme

Standard Byte order is little-endian
"""
import base64
import struct
import uuid


class TSCodingBase:
    """
    A Base Class to Decode and Encode TaleSpire content.

    For Decoding:
    The class stores the binary data and an offset which represents the current position/index we are at in the
    binary data. Each unpack method then increments the offset by the proper amount so we can decode the next
    step without having to feed in the offset index.
    """

    def __init__(self):
        """Initialize the shared encoder and decoder state."""
        self.data = {}
        self._init_data()
        self._version = 0
        self._encode_version = 2
        self._code = None
        self._input_data: bytes = bytes()
        self._output_data: bytearray = bytearray()
        self._offset = 0

    def _init_data(self) -> None:
        """
        This is intended to be overridden by the subclass.
        The data dictionary should be initialized to a default state declaring all the data needed.
        """
        self.data = {
            "version": 1,
        }

    def _code_from_url(self, url: str) -> None:
        """
        Strip out the code from a TaleSpire URL into the `_code` attribute.

        Args:
            url: The URL as copied from TaleSpire.
        """
        # Extract just the code from the URL, this is the last element after splitting via "/"
        # Then replace "_" with "/" after extracting the code.
        #  This was likely done so the URL could be formed properly, the encoded string may contain "/" characters
        #  which are swapped to "_" characters which must not be used by base64 encoding.
        #  So they need to be swapped back.
        self._code = url.split("/")[-1].replace("_", "/")  # The code is stored in the class.

    def _decode(self) -> None:
        """
        Decode ``self._code`` from base64 into binary data and run decode steps.

        Subclasses are responsible for setting ``self._code`` before calling
        this method.
        """
        self._input_data = base64.b64decode(self._code)  # Decode the encoded string into binary data
        self._offset = 0  # Reset the offset index of the binary data
        self._decode_steps()

    def _decode_steps(self) -> None:
        """
        This is meant to be overridden by the subclass.
        Keep these steps as simple as possible, 1 or 2 lines or break them out into another method.
        When the steps are complete all the binary data should be unpacked into `self.data`
        """
        pass

    def _encode(self, do_b64encode: bool = True) -> None:
        """
        Build binary data from ``self.data`` and optionally base64-encode it.

        Subclasses provide the actual packing work in ``_encode_steps`` and
        decide how to expose ``self._code`` to callers.
        """
        self._output_data = bytearray()
        self._encode_steps()
        if do_b64encode:
            self._code = base64.b64encode(self._output_data)

    def _encode_steps(self) -> None:
        """
        This is meant to be overridden by the subclass.
        Keep these steps as simple as possible, 1 or 2 lines or break them out into another method.
        When the steps are complete everything in `self.data` should be packed into `self._binary_data`
        """
        pass

    def _encode_to_url(self, url_key: str, match_input_version: bool = True, force_encode_version: int | None = None) -> str:
        """
        Encode the data to a TaleSpire URL.

        Args:
            url_key: The identifier for the URL ["creature-blueprint", "stat-names"]
            match_input_version: Version will match the version set in `data`
                If set to False it will use the latest version.
            force_encode_version: Force encoding to be in a specific version.

        Returns:
            str: The Encoded TaleSpire URL.
        """
        if force_encode_version:
            self._encode_version = force_encode_version
        elif match_input_version:
            self._encode_version = self._version
        self._encode(do_b64encode=False)
        encoded_data = base64.b64encode(bytes(self._output_data)).decode().replace("/", "_")
        url = f"talespire://{url_key}/{encoded_data}"
        return url

    def _unpack_u8(self) -> int:
        """Unpacks a u8 - Unsigned 8-bit integer (1 byte)"""
        result, = struct.unpack_from("<B", self._input_data, self._offset)
        self._offset += 1
        return result

    def _unpack_u16(self) -> int:
        """Unpacks a u16 - Unsigned Short Integer (2 bytes)"""
        result, = struct.unpack_from("<H", self._input_data, self._offset)
        self._offset += 2
        return result

    def _unpack_u32(self) -> int:
        """Unpacks a u32 - Unsigned 32-bit Integer (4 bytes)"""
        result, = struct.unpack_from("<I", self._input_data, self._offset)
        self._offset += 4
        return result

    def _unpack_u64(self) -> int:
        """Unpacks a u64 - Unsigned 64-bit integer (8 bytes)"""
        result, = struct.unpack_from("<Q", self._input_data, self._offset)
        self._offset += 8
        return result

    def _unpack_utf8(self, num_bytes: int) -> str:
        """
        Unpacks a UTF-8 string of fixed length.

        Args:
            num_bytes (int): Number of bytes to read from the stream.

        Returns:
            bytes: Raw UTF-8 bytes read from the stream.
        """
        result, = struct.unpack_from(f"<{num_bytes}s", self._input_data, self._offset)
        self._offset += num_bytes
        return result

    def _unpack_i32(self) -> int:
        """Unpacks an i32 - Signed 32-bit integer (4 bytes)"""
        result, = struct.unpack_from("<i", self._input_data, self._offset)
        self._offset += 4
        return result

    def _unpack_uuid(self) -> str:
        """Unpacks a UUID - 128-bit identifier (16 bytes)"""
        result, = struct.unpack_from("16s", self._input_data, self._offset)
        self._offset += 16
        return str(uuid.UUID(bytes=result))

    def _unpack_slab_uuid(self) -> str:
        """Unpacks a slab UUID - 128-bit identifier (16 bytes, mixed-endian layout)"""
        fields = struct.unpack_from("<IHH8B", self._input_data, self._offset)
        self._offset += 16
        asset_uuid = uuid.UUID(
            fields=(
                fields[0],
                fields[1],
                fields[2],
                fields[3],
                fields[4],
                int.from_bytes(fields[5:], byteorder="big")
            )
        )
        return str(asset_uuid)

    def _pack_u8(self, value: int) -> None:
        """
        Packs a u8 - Unsigned 8-bit integer (1 byte)

        Args:
            value: The integer value to pack.
        """
        self._output_data.extend(struct.pack("<B", value))

    def _pack_u16(self, value: int) -> None:
        """
        Packs a u16 - Unsigned 16-bit integer (2 bytes)

        Args:
            value: The integer value to pack.
        """
        self._output_data.extend(struct.pack("<H", value))

    def _pack_u32(self, value: int) -> None:
        """
        Packs a u32 - Unsigned 32-bit integer (4 bytes)

        Args:
            value: The integer value to pack.
        """
        self._output_data.extend(struct.pack("<I", value))

    def _pack_u64(self, value: int) -> None:
        """
        Packs a u64 - Unsigned 64-bit Integer (8 bytes)

        Args:
            value: The integer value to pack.
        """
        self._output_data.extend(struct.pack("<Q", value))

    def _pack_uuid(self, uuid_str: str) -> None:
        """
        Packs a UUID - 128-bit identifier (16 bytes)

        Args:
            uuid_str: The UUID string.
        """
        self._output_data.extend(uuid.UUID(uuid_str).bytes)

    def _pack_slab_uuid(self, uuid_str: str):
        """
        Packs a Slab UUID - 128-bit identifier (16 bytes, mixed-endian layout)

        Args:
            uuid_str: The UUID String.
        """
        fields = uuid.UUID(uuid_str).fields

        node_bytes = fields[5].to_bytes(6, byteorder="big")

        self._output_data.extend(
            struct.pack(
            "<IHH8B",
            fields[0], fields[1], fields[2], fields[3], fields[4], *node_bytes
            )
        )

    def _pack_i32(self, value: int):
        """
        Packs an i32 - Signed 32-bit integer (4 bytes)

        Args:
            value: The integer to pack.
        """
        self._output_data.extend(struct.pack("<i", value))
