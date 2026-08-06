import re
from models import Message, Signal

class DBCParser:
    def __init__(self, dbc_file):
        self.dbc_file = dbc_file
        self.messages = {}

    def parse(self):
        current_message = None
        with open(self.dbc_file, "r") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                ##########################################
                # Message
                ##########################################

                if line.startswith("BO_"):
                    parts = line.split()
                    can_id = int(parts[1])
                    name = parts[2].replace(":", "")
                    dlc = int(parts[3])
                    transmitter = parts[4]
                    current_message = Message(
                        can_id=can_id,
                        name=name,
                        dlc=dlc,
                        transmitter=transmitter,
                    )

                    self.messages[can_id] = current_message

                ##########################################
                # Signal
                ##########################################

                elif line.startswith("SG_") and current_message:
                    signal = self.parse_signal(line)
                    current_message.signals.append(signal)

        return self.messages

    def parse_signal(self, line):
        pattern = (
            r"SG_\s+(\w+)\s*:\s*"
            r"(\d+)\|(\d+)@([01])([+-])\s*"
            r"\(([-0-9.]+),([-0-9.]+)\)\s*"
            r"\[([-0-9.]+)\|([-0-9.]+)\]\s*"
            r'"([^"]*)"'
        )

        match = re.search(pattern, line)

        if not match:
            raise ValueError(f"Cannot parse signal:\n{line}")

        return Signal(
            name=match.group(1),
            start_bit=int(match.group(2)),
            length=int(match.group(3)),
            byte_order="little" if match.group(4) == "1" else "big",
            signed=(match.group(5) == "-"),
            factor=float(match.group(6)),
            offset=float(match.group(7)),
            minimum=float(match.group(8)),
            maximum=float(match.group(9)),
            unit=match.group(10),
        )