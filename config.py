"""
Configuration loader for Junaid system.
Loads settings from config.json file.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict


class Config:
    """Configuration manager for Junaid system."""

    def __init__(self, config_path: str = "config.json"):
        """
        Load configuration from JSON file.

        Args:
            config_path: Path to config.json file
        """
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self.load()

    def load(self):
        """Load configuration from file."""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}\n"
                "Please create config.json or copy from config.json.example"
            )

        with open(self.config_path, "r") as f:
            self._config = json.load(f)

        # Validate required sections
        required_sections = [
            "openrouter",
            "cameras",
            "robot",
            "urdf",
            "server",
            "agent",
        ]
        for section in required_sections:
            if section not in self._config:
                raise ValueError(f"Missing required configuration section: {section}")

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'openrouter.api_key')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    # OpenRouter settings
    @property
    def openrouter_api_key(self) -> str:
        return self.get("openrouter.api_key", "")

    @property
    def vlm_model(self) -> str:
        return self.get("openrouter.vlm_model", "google/gemma-3-27b-it:free")

    @property
    def agent_model(self) -> str:
        return self.get("openrouter.agent_model", "google/gemma-2-9b-it:free")

    # Camera settings
    @property
    def camera_gripper_device(self) -> str:
        return self.get("cameras.gripper.device", "/dev/video0")

    @property
    def camera_gripper_enabled(self) -> bool:
        return self.get("cameras.gripper.enabled", True)

    @property
    def camera_front_device(self) -> str:
        return self.get("cameras.front.device", "/dev/video1")

    @property
    def camera_front_enabled(self) -> bool:
        return self.get("cameras.front.enabled", True)

    @property
    def camera_side_device(self) -> str:
        return self.get("cameras.side.device", "/dev/video2")

    @property
    def camera_side_enabled(self) -> bool:
        return self.get("cameras.side.enabled", True)

    def get_camera_config(self, camera_name: str) -> Dict[str, Any]:
        """Get full configuration for a specific camera."""
        return self.get(f"cameras.{camera_name}", {})

    # Robot settings
    @property
    def robot_serial_port(self) -> str:
        return self.get("robot.serial_port", "/dev/ttyUSB0")

    @property
    def robot_baud_rate(self) -> int:
        return self.get("robot.baud_rate", 115200)

    @property
    def robot_timeout(self) -> float:
        return self.get("robot.timeout", 1.0)

    @property
    def robot_enabled(self) -> bool:
        return self.get("robot.enabled", False)

    @property
    def robot_protocol(self) -> str:
        return self.get("robot.protocol", "serial")

    # URDF settings
    @property
    def urdf_path(self) -> str:
        return self.get("urdf.path", "data/urdf/robot.urdf")

    @property
    def urdf_auto_load(self) -> bool:
        return self.get("urdf.auto_load", False)

    # Server settings
    @property
    def backend_host(self) -> str:
        return self.get("server.backend_host", "0.0.0.0")

    @property
    def backend_port(self) -> int:
        return self.get("server.backend_port", 8000)

    @property
    def frontend_port(self) -> int:
        return self.get("server.frontend_port", 3000)

    # Agent settings
    @property
    def tts_enabled(self) -> bool:
        return self.get("agent.tts_enabled", True)

    @property
    def voice_recognition_enabled(self) -> bool:
        return self.get("agent.voice_recognition_enabled", True)

    @property
    def conversation_history_limit(self) -> int:
        return self.get("agent.conversation_history_limit", 100)

    @property
    def vision_timeout(self) -> int:
        return self.get("agent.vision_timeout", 60)

    @property
    def arm_command_timeout(self) -> int:
        return self.get("agent.arm_command_timeout", 30)

    # Logging settings
    @property
    def log_level(self) -> str:
        return self.get("logging.level", "INFO")

    @property
    def log_file(self) -> str:
        return self.get("logging.file", "logs/junaid.log")

    @property
    def log_max_bytes(self) -> int:
        return self.get("logging.max_bytes", 10485760)

    @property
    def log_backup_count(self) -> int:
        return self.get("logging.backup_count", 5)

    def to_dict(self) -> Dict[str, Any]:
        """Get full configuration as dictionary."""
        return self._config.copy()

    def __repr__(self) -> str:
        """String representation of config."""
        return f"Config(file='{self.config_path}')"


# Global config instance
_config_instance = None


def get_config(config_path: str = "config.json") -> Config:
    """
    Get or create global config instance.

    Args:
        config_path: Path to config file

    Returns:
        Config instance
    """
    global _config_instance

    if _config_instance is None:
        _config_instance = Config(config_path)

    return _config_instance


def reload_config(config_path: str = "config.json") -> Config:
    """
    Force reload configuration from file.

    Args:
        config_path: Path to config file

    Returns:
        New Config instance
    """
    global _config_instance
    _config_instance = Config(config_path)
    return _config_instance


if __name__ == "__main__":
    # Test configuration loading
    try:
        config = get_config()
        print("Configuration loaded successfully!")
        print(f"\nOpenRouter API Key: {config.openrouter_api_key[:20]}...")
        print(f"VLM Model: {config.vlm_model}")
        print(f"Agent Model: {config.agent_model}")
        print(f"\nCamera Devices:")
        print(
            f"  Gripper: {config.camera_gripper_device} (enabled: {config.camera_gripper_enabled})"
        )
        print(
            f"  Front: {config.camera_front_device} (enabled: {config.camera_front_enabled})"
        )
        print(
            f"  Side: {config.camera_side_device} (enabled: {config.camera_side_enabled})"
        )
        print(f"\nRobot:")
        print(f"  Serial Port: {config.robot_serial_port}")
        print(f"  Baud Rate: {config.robot_baud_rate}")
        print(f"  Enabled: {config.robot_enabled}")
        print(f"\nURDF Path: {config.urdf_path}")
        print(f"\nServer:")
        print(f"  Backend: {config.backend_host}:{config.backend_port}")
        print(f"  Frontend: {config.frontend_port}")
    except Exception as e:
        print(f"Error loading configuration: {e}")
