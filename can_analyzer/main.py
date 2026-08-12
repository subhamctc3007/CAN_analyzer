from parser.dbc_parser import DBCParser
from parser.trc_parser import TRCParser

from analyzer.traffic_analyzer import TrafficAnalyzer
from analyzer.validator import CANValidator

# ============================================================
# Parse DBC
# ============================================================
dbc_parser = DBCParser(
    "data/kyari_P2/kyari_P2.dbc"
)

db = dbc_parser.parse()

# ============================================================
# Parse TRC
# ============================================================
trc_parser = TRCParser(
    "data/kyari_P2/kyari_P2.trc"
)

frames = trc_parser.parse()

# ============================================================
# Traffic statistics
# ============================================================
analyzer = TrafficAnalyzer(
    frames=frames,
    database=db,
    bitrate=500_000
)

statistics = analyzer.analyze()
analyzer.print_summary()
analyzer.print_bandwidth_summary()

# ============================================================
# DBC / Log validation
# ============================================================
validator = CANValidator(
    database=db,
    statistics=statistics,
)

report = validator.validate()
validator.print_report(report)