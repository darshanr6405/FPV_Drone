#!/usr/bin/env python3
"""
Pixhawk companion computer script (e.g., Raspberry Pi) using pymavlink.
Handles: connection, arming, takeoff, simple waypoint mission, and
telemetry logging.
Install dependency: pip install pymavlink
"""

import time
from pymavlink import mavutil

# ---------------- Connection Config ----------------
CONNECTION_STRING = "/dev/serial0"  # Pi <-> Pixhawk UART, or
'udp:127.0.0.1:14550' for SITL/telemetry radio
BAUD_RATE = 921600  # Match Pixhawk's SERIAL port baud rate (check
SERIALx_BAUD param)

TAKEOFF_ALTITUDE_M = 10
MIN_SAFE_BATTERY_VOLTAGE = 10.5  # example for 3S LiPo, adjust for your
battery


def connect_vehicle():
    print("Connecting to Pixhawk...")
    vehicle = mavutil.mavlink_connection(CONNECTION_STRING, baud=BAUD_RATE)
    vehicle.wait_heartbeat()
    print(f"Heartbeat received (system {vehicle.target_system},
component {vehicle.target_component})")
    return vehicle


def set_mode(vehicle, mode_name):
    mode_id = vehicle.mode_mapping().get(mode_name)
    if mode_id is None:
        print(f"Unknown mode: {mode_name}")
        return False

    vehicle.mav.set_mode_send(
        vehicle.target_system,
        mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
        mode_id
    )

    # Wait for confirmation
    while True:
        ack = vehicle.recv_match(type='HEARTBEAT', blocking=True, timeout=5)
        if ack is None:
            print("Mode change timeout")
            return False
        if ack.custom_mode == mode_id:
            print(f"Mode set to {mode_name}")
            return True


def arm_vehicle(vehicle):
    print("Arming motors...")
    vehicle.mav.command_long_send(
        vehicle.target_system, vehicle.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1, 0, 0, 0, 0, 0, 0
    )
    ack = vehicle.recv_match(type='COMMAND_ACK', blocking=True, timeout=5)
    if ack and ack.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
        print("Armed successfully.")
        return True
    print("Arming failed or timed out.")
    return False


def disarm_vehicle(vehicle):
    vehicle.mav.command_long_send(
        vehicle.target_system, vehicle.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        0, 0, 0, 0, 0, 0, 0
    )
    print("Disarm command sent.")


def takeoff(vehicle, altitude_m):
    print(f"Taking off to {altitude_m}m...")
    vehicle.mav.command_long_send(
        vehicle.target_system, vehicle.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
        0,
        0, 0, 0, 0, 0, 0, altitude_m
    )

    # Monitor altitude until close to target
    while True:
        msg = vehicle.recv_match(type='GLOBAL_POSITION_INT',
blocking=True, timeout=5)
        if msg is None:
            continue
        current_alt = msg.relative_alt / 1000.0  # mm to m
        print(f"Altitude: {current_alt:.1f} m")
        if current_alt >= altitude_m * 0.95:
            print("Reached target altitude.")
            break
        time.sleep(0.5)


def check_battery(vehicle):
    msg = vehicle.recv_match(type='SYS_STATUS', blocking=True, timeout=3)
    if msg is None:
        print("No battery telemetry received.")
        return True  # don't block flight on missing telemetry, but log it

    voltage = msg.voltage_battery / 1000.0  # mV to V
    print(f"Battery voltage: {voltage:.2f} V")
    if voltage < MIN_SAFE_BATTERY_VOLTAGE:
        print("WARNING: Battery below safe threshold!")
        return False
    return True


def send_simple_goto(vehicle, lat, lon, alt):
    """Send drone to a GPS waypoint (works in GUIDED mode)."""
    vehicle.mav.set_position_target_global_int_send(
        0,  # time_boot_ms (not used)
        vehicle.target_system, vehicle.target_component,
        mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
        0b0000111111111000,  # only position enabled
        int(lat * 1e7), int(lon * 1e7), alt,
        0, 0, 0,  # velocity
        0, 0, 0,  # acceleration
        0, 0      # yaw, yaw_rate
    )
    print(f"Sent goto command: lat={lat}, lon={lon}, alt={alt}")


def land(vehicle):
    print("Initiating landing...")
    set_mode(vehicle, "LAND")


def main():
    vehicle = connect_vehicle()

    if not check_battery(vehicle):
        print("Aborting: battery too low to fly safely.")
        return

    if not set_mode(vehicle, "GUIDED"):
        print("Failed to set GUIDED mode. Aborting.")
        return

    if not arm_vehicle(vehicle):
        print("Failed to arm. Check pre-arm errors on GCS.")
        return

    takeoff(vehicle, TAKEOFF_ALTITUDE_M)

    # Example: fly to a waypoint after takeoff (replace with real
coordinates)
    # send_simple_goto(vehicle, 12.9716, 77.5946, TAKEOFF_ALTITUDE_M)
    # time.sleep(20)

    land(vehicle)

    # Wait until disarmed automatically after landing, or force disarm
as failsafe
    time.sleep(15)
    disarm_vehicle(vehicle)


if __name__ == "__main__":
    main()
