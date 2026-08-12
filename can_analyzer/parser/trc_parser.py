import re
from models import CANFrame

class TRCParser:
    """
    Parser for PCAN-View TRC files.
    Currently supports PCAN-View TRC format version 1.1.
    
    Example data line:
        1)      2489.5  Rx         0088  2  20 B0
    Fields:
        Message Number
        Time Offset (ms)
        Type
        CAN ID (hex)
        Data Length
        Data Bytes (hex)
    """

    def __init__(self, trc_file: str):
        self.trc_file = trc_file
        # Information extracted from the TRC header
        self.file_version = None
        self.start_time = None

    def parse(self) -> list[CANFrame]:
        """
        Parse the TRC file.
        Returns:
            List of CANFrame objects.
        """

        frames = []
        with open(self.trc_file, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue

                # ------------------------------------------------
                # Header
                # ------------------------------------------------
                if line.startswith(";$FILEVERSION="):
                    self.file_version = (line.split("=", 1)[1].strip())
                    continue

                if line.startswith(";$STARTTIME="):
                    self.start_time = (line.split("=", 1)[1].strip())
                    continue

                # ------------------------------------------------
                # Comments / header information
                # ------------------------------------------------
                if line.startswith(";"):
                    continue

                # ------------------------------------------------
                # CAN frame
                # ------------------------------------------------
                if self._is_frame_line(line):
                    try:
                        frame = self._parse_frame(line)
                        frames.append(frame)

                    except ValueError as error:
                        raise ValueError(
                            f"Error parsing TRC at line "
                            f"{line_number}:\n"
                            f"{line}\n"
                            f"Reason: {error}"
                        ) from error
        return frames

    # ============================================================
    # Determine whether a line contains a CAN frame
    # ============================================================
    @staticmethod
    def _is_frame_line(line: str) -> bool:
        pattern = (
            r"^\s*\d+\)"
            r"\s+"
            r"[-+]?\d+(?:\.\d+)?"
            r"\s+"
            r"\S+"
            r"\s+"
            r"[0-9A-Fa-f]+"
            r"\s+"
            r"\d+"
        )

        return re.match(pattern, line) is not None

    # ============================================================
    # Parse one CAN frame
    # ============================================================
    @staticmethod
    def _parse_frame(line: str) -> CANFrame:
        """
        Parse one PCAN-View TRC frame.

        Example:
            7) 2504.6 Rx 0400 8
               00 08 00 00 00 00 64 03
        """

        parts = line.split()

        # --------------------------------------------------------
        # Basic fields
        # --------------------------------------------------------

        # Message number
        message_number = int(parts[0].rstrip(")"))

        # PCAN timestamp is in milliseconds
        timestamp_ms = float(parts[1])

        # Rx / Tx
        direction = parts[2]

        # CAN ID is hexadecimal
        can_id = int(parts[3], 16)

        # Data Length Code
        dlc = int(parts[4])

        # --------------------------------------------------------
        # Validate DLC
        # --------------------------------------------------------
        if dlc < 0 or dlc > 8:
            raise ValueError(f"Invalid Classical CAN DLC: {dlc}")

        # --------------------------------------------------------
        # Extract data bytes
        # --------------------------------------------------------
        data_strings = parts[5:]
        if len(data_strings) != dlc:
            raise ValueError(
                f"DLC says {dlc} bytes, "
                f"but {len(data_strings)} bytes were found"
            )

        data = [int(byte, 16) for byte in data_strings]
        timestamp_seconds = timestamp_ms / 1000.0
        
        return CANFrame(
            timestamp=timestamp_seconds,
            can_id=can_id,
            direction=direction,
            dlc=dlc,
            data=data,
        )