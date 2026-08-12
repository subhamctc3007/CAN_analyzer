from parser.dbc_parser import DBCParser
from parser.asc_parser import ASCParser
from parser.trc_parser import TRCParser

dbc_parser = DBCParser("data/kyari_P2/kyari_P2.dbc")
db = dbc_parser.parse()

print("=" * 70)
print("DBC DATABASE")
print("=" * 70)

for message in db.messages.values():
    print()
    print(f"Message: {message.name}")
    print(f"CAN ID:  0x{message.can_id:X}")
    print(f"DLC:     {message.dlc}")
    print(f"TX Node: {message.transmitter}")
    if message.cycle_time_ms is not None:
        print(f"Cycle:   {message.cycle_time_ms} ms")
    else:
        print("Cycle:   Not defined")

    print("Signals:")
    for signal in message.signals:
        print(
            f"  {signal.name:30}"
            f" start={signal.start_bit:<3}"
            f" len={signal.length:<3}"
            f" {signal.byte_order:<6}"
            f" {'signed' if signal.signed else 'unsigned':8}"
            f" factor={signal.factor:<6}"
            f" offset={signal.offset:<6}"
            f" unit={signal.unit}"
        )

# asc = ASCParser("data/sample1/sample.asc")
# frames = asc.parse()

# print("\n")
# print("=" * 70)
# print("ASC")
# print("=" * 70)

# for frame in frames:
#     print(frame)

trc_parser = TRCParser("data/kyari_P2/kyari_P2.trc")
frames = trc_parser.parse()

print()
print("=" * 70)
print("TRC LOG")
print("=" * 70)
print(f"File version: {trc_parser.file_version}")
print(f"Start time:   {trc_parser.start_time}")
print()

for frame in frames[:20]:  # Print only the first 20 frames for readability
    print(
        f"time={frame.timestamp:.4f}s "
        f"ID=0x{frame.can_id:03X} "
        f"{frame.direction} "
        f"DLC={frame.dlc} "
        f"data="
        f"{' '.join(f'{byte:02X}' for byte in frame.data)}"
    )