"""
Example script for sending arm state updates to Junaid.
Use this as a template to integrate with your actual robot control system.
"""

import requests
import time
import math

# Configuration
API_URL = "http://localhost:8000/api/arm-state"


def send_arm_state(joint_positions, gripper_state="open"):
    """
    Send arm state update to Junaid backend.

    Args:
        joint_positions: Dictionary of joint names to positions (in radians)
        gripper_state: "open" or "closed"
    """
    payload = {"joint_positions": joint_positions, "gripper_state": gripper_state}

    try:
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error sending arm state: {e}")
        return None


def simulate_robot_movement():
    """
    Simulate robot arm movement with smooth sinusoidal motion.
    This demonstrates how to continuously update arm state.
    """
    print("Starting robot simulation...")
    print("Sending arm state updates to Junaid...")
    print("Press Ctrl+C to stop")
    print()

    t = 0

    try:
        while True:
            # Generate sinusoidal joint positions
            joint_positions = {
                "shoulder": math.sin(t * 0.5) * 0.8,
                "elbow": math.cos(t * 0.7) * 1.2,
                "wrist": math.sin(t * 0.9) * 0.6,
                "base": math.cos(t * 0.3) * 1.5,
            }

            # Alternate gripper state
            gripper_state = "closed" if int(t) % 4 < 2 else "open"

            # Send update
            result = send_arm_state(joint_positions, gripper_state)

            if result:
                print(
                    f"[{time.strftime('%H:%M:%S')}] Arm state updated - Gripper: {gripper_state}"
                )

            t += 0.1
            time.sleep(0.1)  # 10 Hz update rate

    except KeyboardInterrupt:
        print("\nSimulation stopped")


def test_single_update():
    """Test a single arm state update."""
    print("Testing single arm state update...")

    joint_positions = {
        "joint_1": 0.5,
        "joint_2": 1.2,
        "joint_3": -0.3,
        "joint_4": 0.8,
        "joint_5": 0.0,
    }

    result = send_arm_state(joint_positions, "open")

    if result:
        print("✓ Arm state updated successfully")
        print(f"Response: {result}")
    else:
        print("✗ Failed to update arm state")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "simulate":
        simulate_robot_movement()
    else:
        test_single_update()
        print()
        print("To run continuous simulation:")
        print("  python examples/robot_control.py simulate")
