from dataclasses import dataclass, field

@dataclass
class Signal:
    name: str
    start_bit: int
    length: int
    byte_order: str
    signed: bool
    factor: float
    offset: float
    minimum: float
    maximum: float
    unit: str


@dataclass
class Message:
    can_id: int
    name: str
    dlc: int
    transmitter: str

    signals: list = field(default_factory=list)


@dataclass
class CANFrame:
    timestamp: float
    can_id: int
    dlc: int
    data: list