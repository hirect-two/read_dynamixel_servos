#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Read real-time motor positions from Dynamixel motors connected in series.

- Automatically discovers all motors on the bus (any number, any IDs).
- Continuously reads and prints present positions as a Python list (0–4095 per motor).
- Positions are normalized: after 4095 (360°) values wrap to 0 for any number of revolutions.
- Press Ctrl+C to stop.

Usage (no install required; run from the python/ directory):
  PYTHONPATH=src python read_positions_realtime.py [PORT [BAUDRATE]]

Or install first:  pip install -e .  (use --user if you get permission errors)
  python read_positions_realtime.py [PORT [BAUDRATE]]

Examples:
  PYTHONPATH=src python read_positions_realtime.py
  PYTHONPATH=src python read_positions_realtime.py /dev/ttyUSB0 57600
"""

import sys
import time

# Allow running from python/ without installing: PYTHONPATH=src or run from python/
if __name__ == "__main__":
    from pathlib import Path
    _src = Path(__file__).resolve().parent / "src"
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

# Default port and baud rate (Protocol 2.0 typical)
DEFAULT_PORT = "/dev/ttyACM0"
DEFAULT_BAUDRATE = 57600

# 0–4095 = one revolution (360°); positions wrap to this range for any number of revolutions
POSITION_RANGE = 4096


def position_to_0_4095(raw_position: int) -> int:
    """Normalize position to 0–4095; resets after 4095 (360°) for any number of revolutions."""
    return raw_position % POSITION_RANGE


def main():
    port = DEFAULT_PORT
    baudrate = DEFAULT_BAUDRATE
    if len(sys.argv) >= 2:
        port = sys.argv[1]
    if len(sys.argv) >= 3:
        try:
            baudrate = int(sys.argv[2])
        except ValueError:
            print("Invalid baudrate, using default:", DEFAULT_BAUDRATE)

    try:
        from dynamixel_easy_sdk import Connector
    except ImportError:
        print(
            "Could not import dynamixel_easy_sdk. Install the package from the python folder:\n"
            "  cd python && pip install -e ."
        )
        sys.exit(1)

    print(f"Opening port {port} at {baudrate} baud...")
    try:
        connector = Connector(port, baudrate)
    except Exception as e:
        print("Failed to open port:", e)
        sys.exit(1)

    print("Scanning for motors (broadcast ping)...")
    try:
        motors = connector.createAllMotors()
    except Exception as e:
        print("Scan failed:", e)
        connector.closePort()
        sys.exit(1)

    if not motors:
        print("No motors found on the bus. Check connections and baud rate.")
        connector.closePort()
        sys.exit(1)

    ids = [m.id for m in motors]
    print(f"Found {len(motors)} motor(s), IDs: {ids}")
    print("Streaming positions as list (Ctrl+C to stop).\n")

    try:
        while True:
            positions = []
            for m in motors:
                pos = m.getPresentPosition()
                positions.append(position_to_0_4095(pos))
            print(positions)
            time.sleep(0.02)  # ~50 Hz
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        connector.closePort()


if __name__ == "__main__":
    main()
