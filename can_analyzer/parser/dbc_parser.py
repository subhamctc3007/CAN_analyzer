import re
from models import Message, Signal, CANDatabase

class DBCParser:
    """
    Parser for a DBC file.

    Currently supports:
        - BO_ message definitions
        - SG_ signal definitions
        - BA_ GenMsgCycleTime attributes
    """

    def __init__(self, dbc_file: str):
        self.dbc_file = dbc_file
        self.database = CANDatabase()
        # Keep track of the message currently being parsed.
        self.current_message = None

    def parse(self) -> CANDatabase:
        """
        Parse the complete DBC file.
        Returns:
            CANDatabase containing all parsed messages and signals.
        """

        with open(self.dbc_file, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                # Ignore empty lines
                if not line:
                    continue
                # Ignore comments
                if line.startswith("//"):
                    continue

                try:
                    if re.match(r"^BO_\s+\d+", line):
                        self._parse_message(line)

                    elif re.match(r"^SG_\s+\S+", line):
                        self._parse_signal(line)

                    elif re.match(r'^BA_ "GenMsgCycleTime"', line):
                        self._parse_cycle_time(line)

                except ValueError as error:
                    raise ValueError(
                        f"Error parsing DBC at line {line_number}:\n"
                        f"{line}\n"
                        f"Reason: {error}"
                    ) from error

        return self.database

    # ============================================================
    # Message parsing
    # ============================================================

    def _parse_message(self, line: str) -> None:
        """
        Parse a BO_ line.

        Example:
        BO_ 1024 PCUInfo1: 8 Vector__XXX
        """

        pattern = (
            r"^BO_\s+"
            r"(\d+)\s+"
            r"([^\s:]+)\s*:\s*"
            r"(\d+)\s+"
            r"(\S+)"
        )

        match = re.match(pattern, line)
        if not match:
            raise ValueError(f"Invalid BO_ definition: {line}")

        can_id = int(match.group(1))
        name = match.group(2)
        dlc = int(match.group(3))
        transmitter = match.group(4)
        message = Message(
            can_id=can_id,
            name=name,
            dlc=dlc,
            transmitter=transmitter,
        )

        self.database.add_message(message)
        self.current_message = message

    # ============================================================
    # Signal parsing
    # ============================================================

    def _parse_signal(self, line: str) -> None:
        """
        Parse an SG_ line.

        Example:
        SG_ MotorSpeed : 24|16@1+ (1,0)
        [0|9400] "rpm" Vector__XXX
        """

        if self.current_message is None:
            raise ValueError("Signal encountered before a message definition.")

        pattern = (
            r"^SG_\s+"
            r"(\S+)\s*:\s*"
            r"(\d+)\|(\d+)"
            r"@([01])"
            r"([+-])\s*"
            r"\(([-+]?(?:\d+(?:\.\d*)?|\.\d+)),"
            r"\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\)\s*"
            r"\["
            r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))"
            r"\|"
            r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))"
            r"\]\s*"
            r'"([^"]*)"\s+'
            r"(.+)$"
        )

        match = re.match(pattern, line)
        if not match:
            raise ValueError(f"Invalid SG_ definition: {line}")

        signal_name = match.group(1)

        start_bit = int(match.group(2))
        length = int(match.group(3))

        byte_order = (
            "little"
            if match.group(4) == "1"
            else "big"
        )

        signed = match.group(5) == "-"
        factor = float(match.group(6))
        offset = float(match.group(7))
        minimum = float(match.group(8))
        maximum = float(match.group(9))
        unit = match.group(10)

        # Everything after the unit represents the receiver(s).
        receiver = match.group(11).strip()

        signal = Signal(
            name=signal_name,
            start_bit=start_bit,
            length=length,
            byte_order=byte_order,
            signed=signed,
            factor=factor,
            offset=offset,
            minimum=minimum,
            maximum=maximum,
            unit=unit,
            receiver=receiver,
        )

        self.current_message.signals.append(signal)

    # ============================================================
    # Cycle-time parsing
    # ============================================================

    def _parse_cycle_time(self, line: str) -> None:
        """
        Parse a GenMsgCycleTime attribute.
        
        Example:
        BA_ "GenMsgCycleTime" BO_ 1024 100;
        """

        pattern = (
            r'^BA_\s+"GenMsgCycleTime"\s+'
            r"BO_\s+(\d+)\s+"
            r"(\d+)\s*;"
        )

        match = re.match(pattern, line)
        if not match:
            raise ValueError(
                f"Invalid GenMsgCycleTime definition: {line}"
            )

        can_id = int(match.group(1))
        cycle_time_ms = float(match.group(2))

        message = self.database.get_message(can_id)
        if message is None:
            raise ValueError(
                f"Cycle time specified for unknown "
                f"CAN ID 0x{can_id:X}"
            )

        message.cycle_time_ms = cycle_time_ms