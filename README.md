
  Pixhawk Companion Computer Controller

A Python script that runs on a companion computer (e.g. Raspberry Pi,
Jetson) and communicates with a *Pixhawk flight controller* over
*MAVLink* to perform autonomous arm, takeoff, waypoint navigation, and
landing sequences — with basic pre-flight safety checks.


    Overview

Pixhawk runs its own flight control firmware (ArduPilot or PX4), which
handles all low-level stabilization and motor control. This script does
*not* replace or modify that firmware. Instead, it acts as a companion
process that sends high-level MAVLink commands (arm, takeoff, goto,
land) and reads back telemetry (altitude, battery voltage) to make
autonomous decisions — the same architecture used in real-world mapping,
inspection, and delivery drones.


    Hardware Requirements

  * Pixhawk flight controller (running ArduPilot, tested against
    ArduCopter firmware)
  * Companion computer (Raspberry Pi, Jetson Nano, or similar) with a
    free UART/USB port
  * Serial connection between companion computer and Pixhawk's *TELEM2* port
  * GPS module and properly configured frame (required for GUIDED mode /
    autonomous flight)
  * LiPo battery with voltage monitoring wired to Pixhawk's power module


    Wiring

Companion Computer	Pixhawk
TX	TELEM2 RX
RX	TELEM2 TX
GND	GND

Do *not* power the companion computer from Pixhawk's 5V rail unless your
power module is rated for the additional draw — a separate BEC or USB
power source is recommended.


    Software Requirements

  * Python 3.7+
  * |pymavlink| library

Install dependencies:

bash

|pip install pymavlink|


    Configuration

Before running, set the following params on Pixhawk (via Mission Planner
or QGroundControl) to match the script:

  * |SERIAL2_PROTOCOL| = 2 (MAVLink 2)
  * |SERIAL2_BAUD| = 921 (921600 baud)

Update the connection string in the script if needed:

python

|CONNECTION_STRING = "/dev/serial0"   # for direct UART wiring
# or
CONNECTION_STRING = "udp:127.0.0.1:14550"   # for SITL / telemetry radio testing|

Adjust |TAKEOFF_ALTITUDE_M| and |MIN_SAFE_BATTERY_VOLTAGE| for your
specific battery and mission profile.


    Usage

bash

|python3 pixhawk_control.py|

The script will:

 1. Connect to Pixhawk and wait for a heartbeat
 2. Check battery voltage against a safety threshold
 3. Switch to |GUIDED| mode
 4. Arm the motors
 5. Take off to the configured altitude
 6. (Optional) Fly to a GPS waypoint
 7. Land and disarm


    Safety Notes

?? *This script issues real arm and takeoff commands.* Always:

  * Test with propellers removed first
  * Run with the vehicle restrained before any free flight
  * Have a manual RC override / kill switch active and ready
  * Verify GPS lock and pre-arm checks pass on your ground control
    station before running
  * Confirm local regulations permit autonomous flight in your area

This project is provided for educational and prototyping purposes. The
author assumes no responsibility for damage, injury, or regulatory
violations resulting from its use.


    Firmware Compatibility

Written and tested against *ArduPilot/ArduCopter* mode names (|GUIDED|,
|LAND|). If using *PX4* firmware instead, mode names and some MAVLink
command parameters differ and will need adjustment.


    License

MIT License — feel free to modify and reuse.

