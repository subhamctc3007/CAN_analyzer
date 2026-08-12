from dataclasses import dataclass, field
from models import CANDatabase
from analyzer.statistics import MessageStatistics

@dataclass
class ValidationIssue:
    """One issue detected during DBC/log validation."""

    can_id: int
    issue_type: str
    message: str

@dataclass
class ValidationReport:
    """Complete DBC/log validation report."""

    issues: list[ValidationIssue] = field(default_factory=list)

    def add(
        self,
        can_id: int,
        issue_type: str,
        message: str,
    ) -> None:

        self.issues.append(
            ValidationIssue(
                can_id=can_id,
                issue_type=issue_type,
                message=message,
            )
        )

    @property
    def has_issues(self) -> bool:
        return len(self.issues) > 0

class CANValidator:
    """Validate captured CAN traffic against a DBC."""

    def __init__(
        self,
        database: CANDatabase,
        statistics: dict[int, MessageStatistics],
    ):

        self.database = database
        self.statistics = statistics

    def validate(self) -> ValidationReport:
        report = ValidationReport()
        self._check_unknown_ids(report)
        self._check_dlc(report)
        self._check_missing_messages(report)
        self._check_cycle_times(report)
        return report

    # ============================================================
    # Unknown CAN IDs
    # ============================================================

    def _check_unknown_ids(self, report: ValidationReport) -> None:
        for can_id in self.statistics:
            if self.database.get_message(can_id) is None:
                report.add(
                    can_id=can_id,
                    issue_type="UNKNOWN_ID",
                    message=(
                        f"CAN ID 0x{can_id:03X} "
                        f"appears in the log but is not "
                        f"defined in the DBC."
                    ),
                )

    # ============================================================
    # DLC validation
    # ============================================================

    def _check_dlc(self, report: ValidationReport,) -> None:
        for can_id, stats in self.statistics.items():
            message = self.database.get_message(can_id)
            if message is None:
                continue

            expected_dlc = message.dlc
            for observed_dlc in stats.observed_dlcs:
                if observed_dlc != expected_dlc:
                    report.add(
                        can_id=can_id,
                        issue_type="DLC_MISMATCH",
                        message=(
                            f"{message.name}: expected DLC "
                            f"{expected_dlc}, observed DLC "
                            f"{observed_dlc}."
                        ),
                    )

    # ============================================================
    # Missing messages
    # ============================================================

    def _check_missing_messages(self, report: ValidationReport) -> None:
        for can_id, message in self.database.messages.items():
            if can_id not in self.statistics:
                report.add(
                    can_id=can_id,
                    issue_type="MISSING_MESSAGE",
                    message=(
                        f"{message.name} "
                        f"(0x{can_id:03X}) is defined in "
                        f"the DBC but does not appear "
                        f"in the log."
                    ),
                )

    # ============================================================
    # Cycle time validation
    # ============================================================

    def _check_cycle_times(self, report: ValidationReport,) -> None:
        for can_id, stats in self.statistics.items():
            message = self.database.get_message(can_id)
            if message is None:
                continue

            expected_ms = message.cycle_time_ms
            actual_ms = stats.average_period
            if expected_ms is None or actual_ms is None:
                continue

            actual_ms *= 1000.0

            # For now a simple ±10% tolerance.
            tolerance_ms = expected_ms * 0.10
            if abs(actual_ms - expected_ms) > tolerance_ms:
                report.add(
                    can_id=can_id,
                    issue_type="CYCLE_TIME_MISMATCH",
                    message=(
                        f"{message.name}: expected cycle "
                        f"{expected_ms:.3f} ms, observed "
                        f"{actual_ms:.3f} ms."
                    ),
                )

    def print_report(self,report: ValidationReport,) -> None:
        print()
        print("=" * 90)
        print("DBC / LOG VALIDATION")
        print("=" * 90)

        if not report.has_issues:
            print("No validation issues detected.")
            return

        print(f"Found {len(report.issues)} issue(s):")
        print()
        for issue in report.issues:
            print(
                f"[{issue.issue_type:<20}] "
                f"0x{issue.can_id:03X}  "
                f"{issue.message}"
            )