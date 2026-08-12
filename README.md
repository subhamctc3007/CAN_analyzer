# CAN Network Analyzer

A Python-based CAN bus analysis tool built from scratch to understand and analyze CAN communication in automotive and EV networks.

The goal of this project is to progressively build a feature-rich CAN analyzer capable of parsing DBC files, decoding CAN logs, calculating bus utilization, analyzing message timing, detecting communication issues, and generating useful reports and visualizations.

This project is being developed as an educational journey while implementing concepts used by professional tools such as Vector CANalyzer, CANoe, PCAN Explorer, and Kvaser CAN tools.

---

## Current Features

### DBC Parser

- Parses standard CAN DBC files
- Reads CAN messages (`BO_`)
- Reads CAN signals (`SG_`)
- Stores messages and signals using Python dataclasses
- Builds an in-memory CAN database

### ASC Log Parser

- Parses Vector/PCAN style `.asc` CAN logs
- Extracts
  - Timestamp
  - CAN Identifier
  - DLC
  - Data Bytes
- Converts each log entry into a `CANFrame` object

### Data Models

The project currently uses three core dataclasses:

- `Message`
- `Signal`
- `CANFrame`

These serve as the common data representation used throughout the project.

---

## Project Structure

```
CAN ANALYZER
├── can_analyzer/
|   │
|   ├── analyzer/
|   │
|   ├── data/
|   │   ├── sample.dbc
|   │   ├── sample.asc
|   │   └── sample.trc
|   │
|   ├── outputs/
|   │
|   ├── parser/
|   │   ├── __init__.py
|   │   ├── dbc_parser.py
|   │   ├── trc_parser.py
|   │   └── asc_parser.py
|   │
|   ├── main.py
|   ├── models.py
|   └── requirements.txt
│
├── .gitignore
├── LICENSE
└── README.md
```

---

## Example DBC

```dbc
BO_ 256 Motor_Status: 8 MOTOR

SG_ MotorSpeed
SG_ MotorCurrent
SG_ MotorTemp
SG_ MotorState
```

The parser creates a `Message` object containing all associated `Signal` objects.

---

## Example ASC

```text
0.000000 1 100 Rx d 8 10 27 3C 00 45 01 00 00
0.010000 1 100 Rx d 8 12 27 3D 00 45 01 00 00
```

The parser converts each entry into
```python
CANFrame(
    timestamp=0.000,
    can_id=0x100,
    dlc=8,
    data=[16,39,60,0,69,1,0,0]
)
```

---

## Running

Execute

```bash
python main.py
```

Current output displays

- Parsed CAN messages
- Parsed CAN signals
- Parsed CAN frames

to verify the correctness of the parsers.

---

## Development Roadmap

### Phase 1 — Parsing ✔

- [x] Project structure
- [x] DBC parser
- [x] ASC parser
- [x] TRC parser
- [x] Data models

### Phase 2 — CAN Database

- [x] CANDatabase class
- [ ] Message lookup
- [ ] Signal lookup
- [ ] Decode raw CAN frames

### Phase 3 — Traffic Statistics

- [ ] Message counts
- [ ] Frequency calculation
- [ ] Cycle time analysis
- [ ] Min / Max / Average periods

### Phase 4 — Bus Load

- [ ] Bandwidth per message
- [ ] Overall bus utilization
- [ ] Top bandwidth consumers
- [ ] Classical CAN bit calculations
- [ ] CAN FD support

### Phase 5 — Diagnostics

- [ ] Missing frames
- [ ] Duplicate IDs
- [ ] Unexpected DLC
- [ ] Timing jitter
- [ ] Error frame detection
- [ ] Bus-off detection

### Phase 6 — Visualization

- [ ] Bus load vs time
- [ ] Message frequency plots
- [ ] Timing histograms
- [ ] Pie charts
- [ ] HTML/PDF reports

---

## Future Goals

Eventually this project should be capable of analyzing real CAN logs captured from an Electric Vehicle and provide insights such as

- Overall CAN bus load
- Message timing accuracy
- Communication bottlenecks
- Bandwidth optimization opportunities
- Signal decoding using DBC
- Diagnostic summaries
- Professional-quality analysis reports

---

## Learning Objectives

This project is intended to build a deep understanding of

- CAN Protocol
- DBC file structure
- CAN log formats
- Automotive communication
- Network bandwidth analysis
- CAN timing analysis
- Bus load calculation
- Python software architecture

rather than simply using existing CAN analysis libraries.