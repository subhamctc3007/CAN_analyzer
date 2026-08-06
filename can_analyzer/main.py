from parser.dbc_parser import DBCParser
from parser.asc_parser import ASCParser

dbc = DBCParser("data/sample1/sample.dbc")
messages = dbc.parse()

print("=" * 60)
print("DBC")
print("=" * 60)

for msg in messages.values():
    print()
    print(msg.name)
    print(hex(msg.can_id))
    print(msg.dlc)
    for sig in msg.signals:
        print("   ", sig.name)

asc = ASCParser("data/sample1/sample.asc")
frames = asc.parse()

print("\n")
print("=" * 60)
print("ASC")
print("=" * 60)

for frame in frames:
    print(frame)