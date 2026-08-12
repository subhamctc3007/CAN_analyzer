from dataclasses import dataclass

@dataclass
class CANFrameSize:
    """Calculated size of a Classical CAN standard data frame."""

    base_bits: int
    stuff_bits: int
    stuffed_frame_bits: int
    interframe_bits: int
    bus_occupancy_bits: int

class CANFrameCalculator:
    """
    Calculate the exact transmitted size of a Classical CAN
    standard (11-bit identifier) data frame.

    Assumptions:
        - Classical CAN
        - Standard 11-bit identifier
        - Data frame, not RTR
        - No error frame
        - Normal 3-bit intermission
    """

    INTERFRAME_BITS = 3

    def calculate(self, can_id: int, dlc: int, data: list[int],) -> CANFrameSize:
        if not 0 <= can_id <= 0x7FF:
            raise ValueError(f"CAN ID 0x{can_id:X} is not a standard 11-bit ID.")
        if not 0 <= dlc <= 8:
            raise ValueError(f"Invalid Classical CAN DLC: {dlc}")
        if len(data) != dlc:
            raise ValueError(f"DLC={dlc}, but received {len(data)} data bytes.")

        # --------------------------------------------------------
        # Construct the bits from SOF through the data field.
        # --------------------------------------------------------

        bits = []
        # SOF
        bits.append(0)
        # 11-bit CAN identifier, MSB first
        bits.extend(self._int_to_bits(can_id, 11))
        # RTR = dominant 0 for data frame
        bits.append(0)
        # IDE = dominant 0 for standard frame
        bits.append(0)
        # r0 = dominant 0
        bits.append(0)
        # DLC
        bits.extend(self._int_to_bits(dlc, 4))

        # Data bytes
        for byte in data:
            if not 0 <= byte <= 0xFF:
                raise ValueError(f"Invalid data byte: {byte}")

            bits.extend(self._int_to_bits(byte, 8))

        # --------------------------------------------------------
        # Calculate CRC-15.
        # --------------------------------------------------------

        crc = self._calculate_crc(bits)
        crc_bits = self._int_to_bits(crc, 15)
        bits.extend(crc_bits)

        # Everything from SOF through CRC sequence is stuffed.
        stuff_bits = self._count_stuff_bits(bits)
        stuffed_frame_bits = (
            len(bits) + stuff_bits + 1 + 2 + 7
        )

        base_bits = len(bits) + 1 + 2 + 7
        bus_occupancy_bits = (
            stuffed_frame_bits
            + self.INTERFRAME_BITS
        )

        return CANFrameSize(
            base_bits=base_bits,
            stuff_bits=stuff_bits,
            stuffed_frame_bits=stuffed_frame_bits,
            interframe_bits=self.INTERFRAME_BITS,
            bus_occupancy_bits=bus_occupancy_bits,
        )

    # ============================================================
    # Integer → bit list
    # ============================================================

    @staticmethod
    def _int_to_bits(value: int, width: int,) -> list[int]:
        return [(value >> bit) & 1 for bit in range(width - 1, -1, -1)]

    # ============================================================
    # CAN CRC-15
    # ============================================================

    @staticmethod
    def _calculate_crc(bits: list[int]) -> int:
        # CAN CRC-15 polynomial:
        #
        # x^15 + x^14 + x^10 + x^8
        # + x^7 + x^4 + x^3 + 1
        #
        # Polynomial representation used in CAN:
        # 0x4599

        polynomial = 0x4599
        crc = 0
        for bit in bits:
            crc_msb = (crc >> 14) & 1
            crc <<= 1
            crc &= 0x7FFF
            if crc_msb ^ bit:
                crc ^= polynomial

        return crc

    # ============================================================
    # Bit stuffing
    # ============================================================

    @staticmethod
    def _count_stuff_bits(bits: list[int]) -> int:
        if not bits:
            return 0

        stuff_count = 0
        previous_bit = bits[0]
        consecutive = 1
        for bit in bits[1:]:
            if bit == previous_bit:
                consecutive += 1
                if consecutive == 5:
                    # CAN inserts the opposite bit.
                    stuff_count += 1
                    previous_bit = 1 - bit
                    consecutive = 1
                    continue

            else:
                consecutive = 1

            previous_bit = bit
        return stuff_count