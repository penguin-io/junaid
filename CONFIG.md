# Configuration Guide

The `config.json` file is the central configuration file for the Junaid fault detection system.

## Configuration Structure

### OpenRouter Settings

```json
"openrouter": {
  "api_key": "your-api-key-here",
  "vlm_model": "google/gemma-3-27b-it:free",
  "agent_model": "google/gemma-2-9b-it:free"
}
```

- **api_key**: Your OpenRouter API key for VLM access
- **vlm_model**: Vision-Language Model for image analysis
- **agent_model**: LLM model for the main agent (for future LLM-based coordination)

### Camera Configuration

```json
"cameras": {
  "gripper": {
    "device": "/dev/video0",
    "enabled": true,
    "width": 640,
    "height": 480,
    "fps": 30
  },
  "front": {
    "device": "/dev/video1",
    "enabled": true,
    "width": 640,
    "height": 480,
    "fps": 30
  },
  "side": {
    "device": "/dev/video2",
    "enabled": true,
    "width": 640,
    "height": 480,
    "fps": 30
  }
}
```

- **device**: Linux video device path (e.g., `/dev/video0`, `/dev/video1`)
- **enabled**: Whether to enable this camera feed
- **width**: Camera resolution width in pixels
- **height**: Camera resolution height in pixels
- **fps**: Frames per second for capture

**To find your camera devices:**
```bash
ls -la /dev/video*
v4l2-ctl --list-devices
```

### Robot Configuration

```json
"robot": {
  "serial_port": "/dev/ttyUSB0",
  "baud_rate": 115200,
  "timeout": 1.0,
  "enabled": false,
  "protocol": "serial"
}
```

- **serial_port**: Serial port for robot communication (e.g., `/dev/ttyUSB0`, `/dev/ttyACM0`)
- **baud_rate**: Serial communication speed (common: 9600, 115200)
- **timeout**: Read timeout in seconds
- **enabled**: Whether robot control is enabled
- **protocol**: Communication protocol (currently "serial")

**To find your serial port:**
```bash
ls -la /dev/ttyUSB* /dev/ttyACM*
dmesg | grep tty
```

### URDF Configuration

```json
"urdf": {
  "path": "data/urdf/robot.urdf",
  "auto_load": false
}
```

- **path**: Path to robot URDF file (relative or absolute)
- **auto_load**: Whether to automatically load URDF on startup

### Server Configuration

```json
"server": {
  "backend_host": "0.0.0.0",
  "backend_port": 8000,
  "frontend_port": 3000
}
```

- **backend_host**: Host for backend server (`0.0.0.0` for all interfaces)
- **backend_port**: Port for FastAPI backend (default: 8000)
- **frontend_port**: Port for frontend static server (default: 3000)

### Agent Configuration

```json
"agent": {
  "tts_enabled": true,
  "voice_recognition_enabled": true,
  "conversation_history_limit": 100,
  "vision_timeout": 60,
  "arm_command_timeout": 30
}
```

- **tts_enabled**: Enable text-to-speech responses
- **voice_recognition_enabled**: Enable voice input (requires STT implementation)
- **conversation_history_limit**: Max messages to keep in history
- **vision_timeout**: Timeout for VLM API calls (seconds)
- **arm_command_timeout**: Timeout for robot commands (seconds)

### Logging Configuration

```json
"logging": {
  "level": "INFO",
  "file": "logs/junaid.log",
  "max_bytes": 10485760,
  "backup_count": 5
}
```

- **level**: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- **file**: Path to log file
- **max_bytes**: Max log file size before rotation (bytes)
- **backup_count**: Number of backup log files to keep

## Using the Configuration

### In Python Code

```python
from config import get_config

# Load configuration
config = get_config()

# Access values
api_key = config.openrouter_api_key
vlm_model = config.vlm_model
camera_device = config.camera_front_device
serial_port = config.robot_serial_port
```

### Command Line Testing

```bash
# Test configuration
python config.py

# This will print all loaded configuration values
```

## Environment-Specific Configurations

You can create multiple config files for different environments:

```bash
# Development
config.json

# Production
config.production.json

# Testing
config.test.json
```

Then load the appropriate one:

```python
config = get_config("config.production.json")
```

## Configuration Priority

The system follows this priority order:

1. **Direct arguments** to functions/classes
2. **config.json** file values
3. **Environment variables** (for API keys)
4. **Built-in defaults**

Example:
```python
# This will use the provided key, ignoring config.json
agent = JunaidAgent(openrouter_api_key="my-key")

# This will use config.json values
agent = JunaidAgent()
```

## Common Configuration Scenarios

### Scenario 1: No Physical Robot

```json
"robot": {
  "enabled": false
}
```

The system will simulate robot commands.

### Scenario 2: Single Camera Setup

```json
"cameras": {
  "gripper": { "enabled": false },
  "front": { "device": "/dev/video0", "enabled": true },
  "side": { "enabled": false }
}
```

### Scenario 3: High-Resolution Vision

```json
"cameras": {
  "front": {
    "device": "/dev/video0",
    "width": 1920,
    "height": 1080,
    "fps": 30
  }
}
```

### Scenario 4: Different VLM Model

```json
"openrouter": {
  "vlm_model": "anthropic/claude-3-opus:beta"
}
```

See OpenRouter documentation for available models: https://openrouter.ai/models

## Troubleshooting

### "Configuration file not found"

```bash
# Ensure config.json exists
ls -la config.json

# Or copy from example
cp config.json.example config.json
```

### "Camera device not found"

```bash
# List available cameras
ls -la /dev/video*

# Update config.json with correct device
```

### "Serial port permission denied"

```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER

# Or run with sudo (not recommended)
sudo python backend/server.py
```

### "Invalid API key"

Verify your OpenRouter API key at: https://openrouter.ai/keys

## Best Practices

1. **Never commit API keys** - Use `.gitignore` for `config.json` in production
2. **Use environment variables** for sensitive data in production
3. **Document custom settings** - Add comments in your config
4. **Test after changes** - Run `python config.py` to validate
5. **Backup configurations** - Keep backups of working configs

## Example: Complete Working Configuration

```json
{
  "openrouter": {
    "api_key": "sk-or-v1-YOUR-KEY-HERE",
    "vlm_model": "google/gemma-3-27b-it:free",
    "agent_model": "google/gemma-2-9b-it:free"
  },
  "cameras": {
    "gripper": {
      "device": "/dev/video0",
      "enabled": true,
      "width": 640,
      "height": 480,
      "fps": 30
    },
    "front": {
      "device": "/dev/video1",
      "enabled": true,
      "width": 640,
      "height": 480,
      "fps": 30
    },
    "side": {
      "device": "/dev/video2",
      "enabled": true,
      "width": 640,
      "height": 480,
      "fps": 30
    }
  },
  "robot": {
    "serial_port": "/dev/ttyUSB0",
    "baud_rate": 115200,
    "timeout": 1.0,
    "enabled": true,
    "protocol": "serial"
  },
  "urdf": {
    "path": "data/urdf/my_robot.urdf",
    "auto_load": true
  },
  "server": {
    "backend_host": "0.0.0.0",
    "backend_port": 8000,
    "frontend_port": 3000
  },
  "agent": {
    "tts_enabled": true,
    "voice_recognition_enabled": true,
    "conversation_history_limit": 100,
    "vision_timeout": 60,
    "arm_command_timeout": 30
  },
  "logging": {
    "level": "INFO",
    "file": "logs/junaid.log",
    "max_bytes": 10485760,
    "backup_count": 5
  }
}
```
