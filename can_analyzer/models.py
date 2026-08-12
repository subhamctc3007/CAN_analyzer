from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Signal:
    """Represents a CAN signal defined in a DBC file."""

    name: str
    start_bit: int
    length: int
    byte_order: str       # "little" or "big" endian
    signed: bool
    factor: float
    offset: float
    minimum: float
    maximum: float
    unit: str
    receiver: Optional[str] = None

@dataclass
class Message:
    """Represents a CAN message defined in a DBC file."""

    can_id: int
    name: str
    dlc: int
    transmitter: str

    # Expected periodic transmission time from the DBC.
    # None means the DBC does not define a cycle time.
    cycle_time_ms: Optional[float] = None
    signals: list[Signal] = field(default_factory=list)

@dataclass
class CANFrame:
    """Represents one frame captured in a CAN log."""

    timestamp: float       # in seconds
    can_id: int
    direction: str         # Rx/Tx/etc.
    dlc: int
    data: list[int]

@dataclass
class CANDatabase:
    """Container for all CAN messages defined in a DBC."""

    messages: dict[int, Message] = field(default_factory=dict)

    def add_message(self, message: Message) -> None:
        """Add a CAN message to the database."""
        self.messages[message.can_id] = message

    def get_message(self, can_id: int) -> Optional[Message]:
        """Return a message by CAN ID."""
        return self.messages.get(can_id)

    def get_signal(self, can_id: int, signal_name: str) -> Optional[Signal]:
        """Return a signal by CAN ID and signal name."""

        message = self.get_message(can_id)
        if message is None:
            return None

        for signal in message.signals:
            if signal.name == signal_name:
                return signal

        return None