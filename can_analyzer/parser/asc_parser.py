from models import CANFrame

class ASCParser:
    def __init__(self, asc_file):
        self.asc_file = asc_file

    def parse(self):
        frames = []
        with open(self.asc_file, "r") as file:
            for line in file:
                line = line.strip()
                if (
                    not line
                    or line.startswith("date")
                    or line.startswith("base")
                    or line.startswith("Begin")
                ):
                    continue

                parts = line.split()

                try:
                    timestamp = float(parts[0])
                    can_id = int(parts[2], 16)
                    dlc = int(parts[5])
                    data = [int(x, 16) for x in parts[6 : 6 + dlc]]
                    frame = CANFrame(
                        timestamp=timestamp,
                        can_id=can_id,
                        dlc=dlc,
                        data=data,
                    )

                    frames.append(frame)

                except Exception:
                    continue

        return frames