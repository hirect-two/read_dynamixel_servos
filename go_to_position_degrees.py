#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Move Dynamixel motors to desired positions specified in degrees.

- Edit GOAL_POSITIONS_DEG below: one angle (degrees) per motor, in ascending motor ID order.
- Motors are discovered automatically (same as read_positions_realtime.py).
- Optionally waits until all motors reach their goals, then exits.

Usage (no install required; run from the python/ directory):
  PYTHONPATH=src python go_to_position_degrees.py [PORT [BAUDRATE]]

Or install first:  pip install -e .
  python go_to_position_degrees.py [PORT [BAUDRATE]]

Examples:
  PYTHONPATH=src python go_to_position_degrees.py
  PYTHONPATH=src python go_to_position_degrees.py /dev/ttyACM0 57600
"""

import sys
import time

# Allow running from python/ without installing
if __name__ == "__main__":
    from pathlib import Path
    _src = Path(__file__).resolve().parent / "src"
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

# Default port and baud rate (Protocol 2.0 typical)
DEFAULT_PORT = "/dev/ttyACM0"
DEFAULT_BAUDRATE = 57600

# --- Edit here: desired position in degrees for each motor (in ascending ID order) ---
# Example: 3 motors with IDs 1, 2, 3 -> [angle_id1, angle_id2, angle_id3]
GOAL_POSITIONS_DEG = [
    359.0,    # motor ID 1
    359.0,   # motor ID 2
    359.0,  # motor ID 3
]

# Steps per revolution (0–360°). Common: 4096 for many XL/XM; change if your model differs.
STEPS_PER_REV = 4096

# Wait until all motors are within this many degrees of goal before exiting (None = don't wait)
POSITION_TOLERANCE_DEG = 2.0
# Poll interval while waiting (seconds)
WAIT_POLL_INTERVAL = 0.05


def degrees_to_raw(degrees: float) -> int:
    """Convert angle in degrees to Dynamixel raw position (0–360° -> 0–STEPS_PER_REV-1)."""
    # Normalize to [0, 360); e.g. -90 -> 270
    deg = degrees % 360.0
    steps_per_deg = STEPS_PER_REV / 360.0
    raw = int(round(deg * steps_per_deg))
    if raw >= STEPS_PER_REV:
        raw = STEPS_PER_REV - 1
    return raw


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

    print("Scanning for motors...")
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

    # Sort by ID so order matches GOAL_POSITIONS_DEG
    motors = sorted(motors, key=lambda m: m.id)
    ids = [m.id for m in motors]

    if len(GOAL_POSITIONS_DEG) != len(motors):
        print(
            f"Warning: GOAL_POSITIONS_DEG has {len(GOAL_POSITIONS_DEG)} entries but "
            f"there are {len(motors)} motor(s) (IDs: {ids}). Using first N only."
        )

    print(f"Found {len(motors)} motor(s), IDs: {ids}")
    print("Enabling torque and sending goal positions (degrees -> raw)...")

    try:
        for m in motors:
            m.enableTorque()

        for i, m in enumerate(motors):
            if i >= len(GOAL_POSITIONS_DEG):
                break
            deg = GOAL_POSITIONS_DEG[i]
            raw = degrees_to_raw(deg)
            m.setGoalPosition(raw)
            print(f"  ID {m.id}: {deg} deg -> raw {raw}")

        if POSITION_TOLERANCE_DEG is not None and POSITION_TOLERANCE_DEG > 0:
            tolerance_raw = max(1, int(round(POSITION_TOLERANCE_DEG * STEPS_PER_REV / 360.0)))
            print(f"\nWaiting until all motors within ±{POSITION_TOLERANCE_DEG} deg (raw ±{tolerance_raw})...")
            while True:
                all_ok = True
                for i, m in enumerate(motors):
                    if i >= len(GOAL_POSITIONS_DEG):
                        continue
                    goal_raw = degrees_to_raw(GOAL_POSITIONS_DEG[i])
                    pos = m.getPresentPosition()
                    if abs(pos - goal_raw) > tolerance_raw:
                        all_ok = False
                        break
                if all_ok:
                    print("All motors reached goal.")
                    break
                time.sleep(WAIT_POLL_INTERVAL)
        else:
            print("Goal positions sent (not waiting).")
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        connector.closePort()


if __name__ == "__main__":
    main()
