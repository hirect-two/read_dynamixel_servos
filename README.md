## Python: Install dependencies and run scripts

This section covers installing the Python package and running the helper scripts for reading positions and moving motors by angle.

### Prerequisites

- **Python** 3.6 or newer
- **pip**
- Dynamixel motors connected in series to a USB port (e.g. via USB2Dynamixel or similar adapter)
- On **Linux**: your user must have access to the serial port (see [Serial port permissions](#serial-port-permissions-linux) below)

### Install dependencies

1. Clone the repository (if you haven’t already):
   ```bash
   git clone <your-repo-url>
   cd DynamixelSDKcontrol
   ```

2. Install the Python package from the `python` folder (this installs `dynamixel_sdk`, `dynamixel_easy_sdk`, and pulls in **pyserial**):
   ```bash
   cd <path/to/dynamixelsdkcontrol>
   pip install -e .
   ```
   If you get permission errors, install for your user only:
   ```bash
   pip install -e . --user
   ```

   **Optional:** use a virtual environment to keep dependencies isolated (recommended if you see permission errors with `pip install -e .`):
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # Linux/macOS
   # or: venv\Scripts\activate   # Windows
   pip install -e .
   ```

   If you see **"Permission denied" on `/usr/local/lib/...`** or **"python setup.py develop did not run successfully"**, the editable install is falling back to an old method that needs system write access. Use the virtual environment above, or if you dont want to use virtual env upgrade setuptools and retry: `pip install --user -U "setuptools>=64"` then `pip install -e .`.

3. The package installs:
   - **pyserial** (required for serial communication)
   - **importlib_resources** (only for Python &lt; 3.9)

### Serial port permissions (Linux)

To access `/dev/ttyACM0` or `/dev/ttyUSB0` without `sudo`, add your user to the `dialout` group:

```bash
sudo usermod -aG dialout $USER
```

Log out and back in (or reboot) for the change to take effect. Check the port name with:

```bash
ls /dev/ttyACM* /dev/ttyUSB* 2>/dev/null
```

---

### 1. Read positions in real time

**Script:** `python/read_positions_realtime.py`

- Discovers all motors on the bus and streams their present positions as a list (0–4095 per motor, ~50 Hz).
- Press **Ctrl+C** to stop.

**Commands:**

| Command | Description |
|--------|-------------|
| `python3 read_positions_realtime.py` | Use default port `/dev/ttyACM0` and baud rate `57600` |
| `python3 read_positions_realtime.py /dev/ttyUSB0` | Use port `/dev/ttyUSB0`, default baud rate |
| `python3 read_positions_realtime.py /dev/ttyUSB0 115200` | Use port `/dev/ttyUSB0` and baud rate `115200` |

**Without installing the package** (run from `python/`):

```bash
cd python
PYTHONPATH=src python3 read_positions_realtime.py
PYTHONPATH=src python3 read_positions_realtime.py /dev/ttyUSB0 57600
```

**After `pip install -e .`** (from any directory where the package is on `PYTHONPATH`, or from `python/`):

```bash
cd python
python3 read_positions_realtime.py
python3 read_positions_realtime.py /dev/ttyUSB0 57600
```

---

### 2. Move motors to positions (degrees)

**Script:** `python/go_to_position_degrees.py`

- Discovers all motors, then sends goal positions in **degrees** (one value per motor, in ascending motor ID order).
- You must **edit** `GOAL_POSITIONS_DEG` inside the file to set the desired angles (see script header).
- By default it waits until all motors are within 2° of the goal before exiting.

**Commands:**

| Command | Description |
|--------|-------------|
| `python3 go_to_position_degrees.py` | Default port `/dev/ttyACM0`, baud rate `57600` |
| `python3 go_to_position_degrees.py /dev/ttyUSB0` | Use port `/dev/ttyUSB0` |
| `python3 go_to_position_degrees.py /dev/ttyUSB0 115200` | Port and baud rate specified |

**Without installing the package** (run from `python/`):

```bash
cd python
PYTHONPATH=src python3 go_to_position_degrees.py
PYTHONPATH=src python3 go_to_position_degrees.py /dev/ttyACM0 57600
```

**After `pip install -e .`** (from `python/` or with package on `PYTHONPATH`):

```bash
cd python
python3 go_to_position_degrees.py
python3 go_to_position_degrees.py /dev/ttyUSB0 115200
```

**Config inside the script:**

- **`GOAL_POSITIONS_DEG`** — List of target angles in degrees, one per motor (ascending ID order). Example: `[90.0, 180.0, 270.0]` for three motors.
- **`STEPS_PER_REV`** — Default `4096` (common for many XL/XM models). Change if your model uses a different resolution.
- **`POSITION_TOLERANCE_DEG`** — How close (in degrees) motors must be to goal before the script exits (default `2.0`). Set to `None` to send goals and exit without waiting.

---

### Default port and baud rate

Both scripts use:

- **Port:** `/dev/ttyACM0` (Linux), or override with the first argument.
- **Baud rate:** `57600` (Protocol 2.0 typical), or override with the second argument.

On Windows, use a port like `COM3` instead of `/dev/ttyACM0`.


(* Dynamic library (*.dll, *.so, and *.dylib files) / .dll: dynamic-link library on Windows / .so: shared object on Linux / .dylib: dynamic library on MacOS)

For more information on ROS Packages for Dynamixel SDK, please refer to the ROS wiki pages below.
- http://wiki.ros.org/dynamixel_sdk
- http://wiki.ros.org/dynamixel_workbench
- http://wiki.ros.org/dynamixel_workbench_msgs