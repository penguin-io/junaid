#!/usr/bin/env python3
"""
Configuration validator and viewer for Junaid system.
Run this to check your config.json settings.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_config


def check_device_exists(device_path: str, device_type: str) -> bool:
    """Check if a device file exists."""
    if Path(device_path).exists():
        print(f"  ✓ {device_type} found: {device_path}")
        return True
    else:
        print(f"  ✗ {device_type} NOT found: {device_path}")
        return False


def validate_config():
    """Validate and display configuration."""
    print("=" * 70)
    print("JUNAID CONFIGURATION VALIDATOR")
    print("=" * 70)
    print()

    # Load configuration
    try:
        config = get_config()
        print("✓ Configuration loaded successfully from config.json")
    except FileNotFoundError as e:
        print(f"✗ ERROR: {e}")
        print("\nPlease create config.json file.")
        print("You can copy config.json.example as a starting point.")
        return False
    except Exception as e:
        print(f"✗ ERROR loading configuration: {e}")
        return False

    print()
    print("-" * 70)
    print("OPENROUTER CONFIGURATION")
    print("-" * 70)

    api_key = config.openrouter_api_key
    if api_key:
        masked_key = api_key[:15] + "..." + api_key[-8:] if len(api_key) > 23 else "***"
        print(f"✓ API Key: {masked_key}")
    else:
        print("✗ API Key: NOT SET")

    print(f"✓ VLM Model: {config.vlm_model}")
    print(f"✓ Agent Model: {config.agent_model}")

    print()
    print("-" * 70)
    print("CAMERA CONFIGURATION")
    print("-" * 70)

    cameras = ["gripper", "front", "side"]
    camera_status = {}

    for camera in cameras:
        camera_config = config.get_camera_config(camera)
        device = camera_config.get("device", "NOT SET")
        enabled = camera_config.get("enabled", False)

        print(f"\n{camera.upper()} Camera:")
        print(f"  Device: {device}")
        print(f"  Enabled: {enabled}")
        print(
            f"  Resolution: {camera_config.get('width')}x{camera_config.get('height')}"
        )
        print(f"  FPS: {camera_config.get('fps')}")

        if enabled:
            exists = check_device_exists(device, "Camera device")
            camera_status[camera] = exists
        else:
            print(f"  ⚠ Camera disabled in config")
            camera_status[camera] = None

    print()
    print("-" * 70)
    print("ROBOT CONFIGURATION")
    print("-" * 70)

    print(f"Serial Port: {config.robot_serial_port}")
    print(f"Baud Rate: {config.robot_baud_rate}")
    print(f"Timeout: {config.robot_timeout}s")
    print(f"Enabled: {config.robot_enabled}")
    print(f"Protocol: {config.robot_protocol}")

    if config.robot_enabled:
        robot_exists = check_device_exists(config.robot_serial_port, "Serial port")
    else:
        print("  ⚠ Robot disabled in config (simulation mode)")
        robot_exists = None

    print()
    print("-" * 70)
    print("URDF CONFIGURATION")
    print("-" * 70)

    urdf_path = config.urdf_path
    print(f"URDF Path: {urdf_path}")
    print(f"Auto Load: {config.urdf_auto_load}")

    if Path(urdf_path).exists():
        print(f"  ✓ URDF file found")
        urdf_exists = True
    else:
        print(f"  ⚠ URDF file not found (will need to upload)")
        urdf_exists = False

    print()
    print("-" * 70)
    print("SERVER CONFIGURATION")
    print("-" * 70)

    print(f"Backend: {config.backend_host}:{config.backend_port}")
    print(f"Frontend: Port {config.frontend_port}")

    print()
    print("-" * 70)
    print("AGENT CONFIGURATION")
    print("-" * 70)

    print(f"TTS Enabled: {config.tts_enabled}")
    print(f"Voice Recognition: {config.voice_recognition_enabled}")
    print(f"History Limit: {config.conversation_history_limit} messages")
    print(f"Vision Timeout: {config.vision_timeout}s")
    print(f"Arm Command Timeout: {config.arm_command_timeout}s")

    print()
    print("-" * 70)
    print("LOGGING CONFIGURATION")
    print("-" * 70)

    print(f"Level: {config.log_level}")
    print(f"File: {config.log_file}")
    print(f"Max Size: {config.log_max_bytes / 1024 / 1024:.1f} MB")
    print(f"Backup Count: {config.log_backup_count}")

    # Create logs directory if it doesn't exist
    log_dir = Path(config.log_file).parent
    if not log_dir.exists():
        log_dir.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created log directory: {log_dir}")

    print()
    print("=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)

    issues = []
    warnings = []

    # Check for issues
    if not api_key:
        issues.append("OpenRouter API key is not set")

    enabled_cameras = [c for c, status in camera_status.items() if status is not None]
    missing_cameras = [c for c, status in camera_status.items() if status is False]

    if missing_cameras:
        warnings.append(f"Camera devices not found: {', '.join(missing_cameras)}")

    if config.robot_enabled and robot_exists is False:
        warnings.append("Robot is enabled but serial port not found")

    if config.urdf_auto_load and not urdf_exists:
        warnings.append("URDF auto-load enabled but file not found")

    # Print summary
    if issues:
        print("\n❌ ISSUES FOUND:")
        for issue in issues:
            print(f"  • {issue}")

    if warnings:
        print("\n⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  • {warning}")

    if not issues and not warnings:
        print("\n✓ Configuration is valid!")
        print("✓ All checks passed")
    elif not issues:
        print("\n✓ Configuration is valid with warnings")
        print("  System will work but some features may be limited")
    else:
        print("\n✗ Configuration has issues that need to be fixed")
        return False

    print()
    print("=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)
    print()

    if missing_cameras:
        print("To find available cameras:")
        print("  ls -la /dev/video*")
        print("  v4l2-ctl --list-devices")
        print()

    if config.robot_enabled and robot_exists is False:
        print("To find serial ports:")
        print("  ls -la /dev/ttyUSB* /dev/ttyACM*")
        print("  dmesg | grep tty")
        print()
        print("If you don't have a robot, set 'enabled': false in config.json")
        print()

    if not urdf_exists:
        print("To add a URDF file:")
        print(f"  Place your robot.urdf file at: {urdf_path}")
        print("  Or upload via the web interface")
        print()

    print("To start the system:")
    print("  ./start.sh")
    print()
    print("=" * 70)

    return True


if __name__ == "__main__":
    try:
        success = validate_config()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nValidation interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
