from models import CANFrame, CANDatabase
from analyzer.statistics import MessageStatistics

class TrafficAnalyzer:
    """Analyze CAN traffic from a list of CAN frames."""

    def __init__(self, frames: list[CANFrame], database: CANDatabase, bitrate: int = 500_000):
        self.frames = frames
        self.database = database
        self.statistics: dict[int, MessageStatistics] = {}
        self.bitrate: int = bitrate


    def analyze(self) -> dict[int, MessageStatistics]:
        """Generate statistics for every CAN ID."""

        for frame in self.frames:
            if frame.can_id not in self.statistics:
                stats = MessageStatistics(can_id=frame.can_id)
                message = self.database.get_message(frame.can_id)
                if message is not None:
                    stats.message_name = message.name

                self.statistics[frame.can_id] = stats

            self.statistics[frame.can_id].add_frame(frame)

        return self.statistics

    def print_summary(self) -> None:
        print()
        print("=" * 90)
        print("CAN TRAFFIC SUMMARY")
        print("=" * 90)
        print(
            f"{'ID':<8}"
            f"{'Message':<25}"
            f"{'DLC':<6}"
            f"{'Frames':<10}"
            f"{'Freq (Hz)':<12}"
            f"{'Period (ms)':<14}"
        )

        print("-" * 90)

        for can_id in sorted(self.statistics):
            stats = self.statistics[can_id]
            frequency = (
                f"{stats.frequency:.2f}"
                if stats.frequency is not None
                else "-"
            )

            period = (
                f"{stats.average_period * 1000:.3f}"
                if stats.average_period is not None
                else "-"
            )

            print(
                f"0x{can_id:03X}  "
                f"{stats.message_name:<25}"
                f"{', '.join(str(dlc) for dlc in sorted(stats.observed_dlcs)):<6}"
                f"{stats.frame_count:<10}"
                f"{frequency:<12}"
                f"{period:<14}"
            )

    def total_bandwidth_bps(self) -> float:
        return sum(
            stats.bandwidth_bps or 0
            for stats in self.statistics.values()
        )

    def total_load_percent(self) -> float:
        return (
            (self.total_bandwidth_bps() / self.bitrate) * 100
        )

    def ranked_by_bandwidth(self):
        """Return messages from highest to lowest bandwidth."""

        return sorted(
            self.statistics.values(),
            key=lambda stats: (
                stats.bandwidth_bps or 0
            ),
            reverse=True,
        )

    def print_bandwidth_summary(self):
        print()
        print("=" * 100)
        print("CAN BANDWIDTH ANALYSIS")
        print("=" * 100)
        print(
            f"{'ID':<8}"
            f"{'Message':<25}"
            f"{'Frames':<10}"
            f"{'Avg Bits':<10}"
            f"{'Bit/s':<14}"
            f"{'Load %':<10}"
        )

        print("-" * 100)
        for stats in self.ranked_by_bandwidth():
            bandwidth = stats.bandwidth_bps or 0
            load = (bandwidth / self.bitrate) * 100
            avg_bits = (stats.average_frame_bits or 0)
            print(
                f"0x{stats.can_id:03X}  "
                f"{stats.message_name:<25}"
                f"{stats.frame_count:<10}"
                f"{avg_bits:<10.2f}"
                f"{bandwidth:<14.2f}"
                f"{load:<10.3f}"
            )

        print("-" * 100)
        total = self.total_bandwidth_bps()
        print(
            f"{'TOTAL':<8}"
            f"{'':<25}"
            f"{'':<10}"
            f"{'':<10}"
            f"{total:<14.2f}"
            f"{total / self.bitrate * 100:<10.3f}"
        )









# from models import CANFrame, CANDatabase
# from analyzer.statistics import MessageStatistics


# class TrafficAnalyzer:
#     """Analyze CAN traffic from a list of CAN frames."""

#     def __init__(
#         self,
#         frames: list[CANFrame],
#         database: CANDatabase,
#         bitrate: int = 500_000,
#     ):

#         self.frames = frames
#         self.database = database
#         self.statistics: dict[int, MessageStatistics] = {}
#         self.bitrate = bitrate

#     # ============================================================
#     # Generate statistics
#     # ============================================================

#     def analyze(self) -> dict[int, MessageStatistics]:
#         """Generate statistics for every CAN ID."""

#         for frame in self.frames:

#             if frame.can_id not in self.statistics:

#                 stats = MessageStatistics(
#                     can_id=frame.can_id
#                 )

#                 message = self.database.get_message(
#                     frame.can_id
#                 )

#                 if message is not None:
#                     stats.message_name = message.name

#                 self.statistics[frame.can_id] = stats

#             self.statistics[frame.can_id].add_frame(frame)

#         return self.statistics

#     # ============================================================
#     # Traffic summary
#     # ============================================================

#     def print_summary(self) -> None:

#         print()
#         print("=" * 90)
#         print("CAN TRAFFIC SUMMARY")
#         print("=" * 90)

#         print(
#             f"{'ID':<8}"
#             f"{'Message':<25}"
#             f"{'DLC':<8}"
#             f"{'Frames':<10}"
#             f"{'Freq (Hz)':<12}"
#             f"{'Period (ms)':<14}"
#         )

#         print("-" * 90)

#         for can_id in sorted(self.statistics):

#             stats = self.statistics[can_id]

#             frequency = (
#                 f"{stats.frequency:.2f}"
#                 if stats.frequency is not None
#                 else "-"
#             )

#             period = (
#                 f"{stats.average_period * 1000:.3f}"
#                 if stats.average_period is not None
#                 else "-"
#             )

#             observed_dlc = ",".join(
#                 str(dlc)
#                 for dlc in sorted(stats.observed_dlcs)
#             )

#             print(
#                 f"0x{can_id:03X}  "
#                 f"{stats.message_name:<25}"
#                 f"{observed_dlc:<8}"
#                 f"{stats.frame_count:<10}"
#                 f"{frequency:<12}"
#                 f"{period:<14}"
#             )

#     # ============================================================
#     # Total bandwidth
#     # ============================================================

#     def total_bandwidth_bps(self) -> float:

#         return sum(
#             stats.bandwidth_bps or 0
#             for stats in self.statistics.values()
#         )

#     # ============================================================
#     # Total bus load
#     # ============================================================

#     def total_load_percent(self) -> float:

#         return (
#             self.total_bandwidth_bps()
#             / self.bitrate
#             * 100
#         )

#     # ============================================================
#     # Rank CAN IDs by bandwidth
#     # ============================================================

#     def ranked_by_bandwidth(
#         self,
#     ) -> list[MessageStatistics]:

#         return sorted(
#             self.statistics.values(),
#             key=lambda stats: (
#                 stats.bandwidth_bps or 0
#             ),
#             reverse=True,
#         )

#     # ============================================================
#     # Bandwidth summary
#     # ============================================================

#     def print_bandwidth_summary(self) -> None:

#         print()
#         print("=" * 100)
#         print("CAN BANDWIDTH ANALYSIS")
#         print("=" * 100)

#         print(
#             f"{'ID':<8}"
#             f"{'Message':<25}"
#             f"{'Frames':<10}"
#             f"{'Avg Bits':<12}"
#             f"{'Bit/s':<14}"
#             f"{'Load %':<10}"
#         )

#         print("-" * 100)

#         ranked = self.ranked_by_bandwidth()

#         for stats in ranked:

#             bandwidth = (
#                 stats.bandwidth_bps or 0
#             )

#             load = (
#                 bandwidth
#                 / self.bitrate
#                 * 100
#             )

#             avg_bits = (
#                 stats.average_frame_bits or 0
#             )

#             print(
#                 f"0x{stats.can_id:03X}  "
#                 f"{stats.message_name:<25}"
#                 f"{stats.frame_count:<10}"
#                 f"{avg_bits:<12.2f}"
#                 f"{bandwidth:<14.2f}"
#                 f"{load:<10.3f}"
#             )

#         print("-" * 100)

#         total = self.total_bandwidth_bps()

#         print(
#             f"{'TOTAL':<8}"
#             f"{'':<25}"
#             f"{'':<10}"
#             f"{'':<12}"
#             f"{total:<14.2f}"
#             f"{total / self.bitrate * 100:<10.3f}"
#         )