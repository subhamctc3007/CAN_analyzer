from dataclasses import dataclass, field
from typing import Optional
from models import CANFrame

from analyzer.can_frame import CANFrameCalculator

@dataclass
class MessageStatistics:
    """Statistics for one CAN ID."""

    can_id: int
    message_name: str = "UNKNOWN"
    frame_count: int = 0
    # All DLC values observed for this CAN ID
    observed_dlcs: set[int] = field(default_factory=set)
    first_timestamp: Optional[float] = None
    last_timestamp: Optional[float] = None
    periods: list[float] = field(default_factory=list)
    frame_bits: list[int] = field(default_factory=list)

    _calculator: CANFrameCalculator = field(
        default_factory=CANFrameCalculator,
        init=False,
        repr=False,
    )

    def add_frame(self, frame: CANFrame) -> None:
        """Add one CAN frame to the statistics."""

        self.frame_count += 1
        self.observed_dlcs.add(frame.dlc)

        frame_size = self._calculator.calculate(
            can_id=frame.can_id,
            dlc=frame.dlc,
            data=frame.data,
        )
        self.frame_bits.append(frame_size.bus_occupancy_bits)
        
        if self.last_timestamp is None:
            self.first_timestamp = frame.timestamp
        else:
            period = (frame.timestamp - self.last_timestamp)
            self.periods.append(period)

        self.last_timestamp = frame.timestamp

    @property
    def duration(self) -> Optional[float]:
        if(self.first_timestamp is None or self.last_timestamp is None):
            return None

        return self.last_timestamp - self.first_timestamp

    @property
    def average_period(self) -> Optional[float]:
        if not self.periods:
            return None

        return sum(self.periods) / len(self.periods)

    @property
    def frequency(self) -> Optional[float]:
        period = self.average_period
        if period is None or period == 0:
            return None

        return 1.0 / period

    @property
    def minimum_period(self) -> Optional[float]:
        if not self.periods:
            return None

        return min(self.periods)

    @property
    def maximum_period(self) -> Optional[float]:
        if not self.periods:
            return None

        return max(self.periods)

    @property
    def total_bus_bits(self) -> int:
        return sum(self.frame_bits)

    @property
    def average_frame_bits(self) -> Optional[float]:
        if not self.frame_bits:
            return None

        return (
            sum(self.frame_bits)
            / len(self.frame_bits)
        )

    @property
    def bandwidth_bps(self) -> Optional[float]:
        if (
            self.duration is None
            or self.duration <= 0
        ):
            return None

        return (
            self.total_bus_bits
            / self.duration
        )