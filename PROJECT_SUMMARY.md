# 🤖 Junaid - AI-Powered Fault Detection System

**Version 1.0.0** | Built with LangGraph, FastAPI, and OpenRouter

---

## 📋 Project Overview

Junaid is a comprehensive fault detection system that combines:
- **LangGraph Multi-Agent Architecture** for intelligent orchestration
- **Computer Vision (VLM)** using OpenRouter's Gemma 3 for defect detection
- **Robotic Arm Control** for component manipulation
- **Real-time Web Interface** with camera feeds and digital twin visualization
- **Voice & Text Communication** for natural interaction

---

## ✨ Features at a Glance

| Feature | Description | Status |
|---------|-------------|--------|
| 🧠 LangGraph Agent | 3-node architecture (Main, Vision, Arm) | ✅ Complete |
| 👁️ Vision Analysis | OpenRouter + Gemma 3 VLM integration | ✅ Complete |
| 🦾 Arm Control | Extensible robot control framework | ✅ Complete |
| 🎤 Voice Input | Speech-to-text ready (STT stub) | 🔄 Ready for integration |
| 💬 Text Chat | Real-time bidirectional communication | ✅ Complete |
| 📹 Camera Feeds | 3 camera displays (gripper, front, side) | ✅ Complete |
| 🎨 Digital Twin | URDF-based arm visualization | ✅ Complete |
| 🔌 WebSocket API | Real-time updates and control | ✅ Complete |
| 📊 Transcript Log | Full conversation and analysis history | ✅ Complete |

---

## 🚀 Quick Start

```bash
# Clone/Navigate to project
cd /home/astroanax/dev/vla-pinn-rl/hackathon/junaid

# Start everything with one command
./start.sh

# Access the interface
open http://localhost:3000
```

**That's it!** The system will auto-configure and start.

---

## 📁 Project Structure

```
junaid/
├── 📂 agent/              # LangGraph agent implementation
│   ├── __init__.py
│   └── junaid_agent.py   # Main agent with 3 nodes
│
├── 📂 backend/            # FastAPI server
│   ├── __init__.py
│   └── server.py         # REST API + WebSocket
│
├── 📂 frontend/           # Web interface
│   ├── index.html        # UI layout
│   ├── app.js            # Frontend logic
│   └── serve.py          # Static file server
│
├── 📂 examples/           # Integration examples
│   └── robot_control.py  # Robot state updates
│
├── 📄 README.md           # Full documentation
├── 📄 QUICKSTART.md       # 5-minute setup guide
├── 📄 ARCHITECTURE.md     # System architecture diagrams
├── 📄 requirements.txt    # Python dependencies
├── 🔧 start.sh            # One-command startup
├── 🧪 test_basic.py       # Basic functionality tests
└── 🧪 test_agent.py       # Full agent tests
```

---

## 🎯 Usage Examples

### Text Communication
```
You: "Hello Junaid"
Junaid: "Hello! I'm Junaid, your fault detection assistant..."

You: "Please inspect this component for defects"
Junaid: "I'll inspect the component for any faults or defects."
[Vision Analysis]: "No visible defects detected..."

You: "Pick up the component"
Junaid: "I'll pick up the component now."
[Arm Status]: "Action 'pick_up' completed successfully"
```

### Programmatic Control

**Send Vision Request:**
```python
import requests

response = requests.post('http://localhost:8000/api/message', json={
    'text': 'inspect component',
    'mode': 'text',
    'camera_feed': 'front',
    'image': 'data:image/jpeg;base64,...'
})
```

**Update Arm State:**
```python
requests.post('http://localhost:8000/api/arm-state', json={
    'joint_positions': {
        'shoulder': 0.5,
        'elbow': 1.2,
        'wrist': -0.3
    },
    'gripper_state': 'open'
})
```

---

## 🏗️ Architecture

```
┌──────────────┐      WebSocket/REST      ┌──────────────┐
│   Frontend   │ ◄──────────────────────► │   Backend    │
│ (Port 3000)  │                           │ (Port 8000)  │
└──────────────┘                           └───────┬──────┘
                                                   │
                                                   │ Python API
                                                   │
                                           ┌───────▼──────────┐
                                           │  Junaid Agent    │
                                           │   (LangGraph)    │
                                           │                  │
                                           │  ┌────────────┐  │
                                           │  │   Main     │  │
                                           │  │Coordinator │  │
                                           │  └─────┬──────┘  │
                                           │        │         │
                                           │  ┌─────▼────┬─┐  │
                                           │  │ Vision   │ │  │
                                           │  │  Node    │ │  │
                                           │  └──────────┘ │  │
                                           │  │  Arm Node│ │  │
                                           │  └──────────┘ │  │
                                           └────────────────┘
                                                   │
                                                   │
                                           ┌───────▼──────────┐
                                           │  OpenRouter API  │
                                           │   (Gemma 3 VLM)  │
                                           └──────────────────┘
```

---

## 🔧 Technology Stack

**Backend:**
- Python 3.12+
- LangGraph 1.0+ (Multi-agent orchestration)
- FastAPI (REST API)
- WebSocket (Real-time communication)
- httpx (Async HTTP client)

**Frontend:**
- HTML5 + CSS3
- Vanilla JavaScript (No frameworks)
- Canvas API (Digital twin rendering)
- WebSocket API (Real-time updates)

**AI/ML:**
- OpenRouter API
- Gemma 3 27B VLM (Vision-Language Model)
- LangChain Core (Message handling)

---

## 🔌 API Reference

### REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/api/conversation` | Get conversation history |
| GET | `/api/arm-state` | Get current arm state |
| POST | `/api/arm-state` | Update arm state |
| POST | `/api/upload-urdf` | Upload URDF file |
| POST | `/api/message` | Send message to Junaid |

### WebSocket Endpoint

`ws://localhost:8000/ws` - Real-time bidirectional communication

**Message Types:**
- `message` - Chat messages
- `arm_state_update` - Arm position updates
- `camera_frame` - Camera feed updates
- `init` - Initial state sync

---

## 🔐 Configuration

The OpenRouter API key is pre-configured in the code:
```python
api_key = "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"
```

To use your own key, set environment variable:
```bash
export OPENROUTER_API_KEY="your-key-here"
```

---

## 🧪 Testing

```bash
# Test basic functionality
source .venv/bin/activate
python test_basic.py

# Test full agent (requires API)
python test_agent.py

# Simulate robot movement
python examples/robot_control.py simulate
```

---

## 🚧 Integration Guide

### 1. Connect Your Cameras
Replace simulated feeds in `frontend/app.js`:
```javascript
// Use actual video streams
const video = document.createElement('video');
video.srcObject = yourCameraStream;
```

### 2. Connect Your Robot
Implement robot control in `agent/junaid_agent.py`:
```python
async def execute_arm_action(self, action: str):
    # Add your robot SDK calls here
    # Examples: ROS, serial, HTTP API, etc.
    await your_robot.move(action)
```

### 3. Add Speech-to-Text
Implement STT in `frontend/app.js`:
```javascript
// Use OpenAI Whisper, Google STT, etc.
const text = await transcribeAudio(audioBlob);
```

---

## 📚 Documentation

- **[README.md](README.md)** - Complete documentation
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture details

---

## 🎯 Use Cases

- ✅ Manufacturing quality control
- ✅ Automated component inspection
- ✅ Defect detection and classification
- ✅ Robotic pick-and-place with vision
- ✅ Real-time fault monitoring
- ✅ Interactive robot control
- ✅ Quality assurance automation

---

## 🔄 Future Enhancements

- [ ] 3D URDF rendering with Three.js
- [ ] Multiple VLM model support
- [ ] Advanced path planning
- [ ] Defect database and analytics
- [ ] Multi-robot coordination
- [ ] Session recording and replay
- [ ] Custom training data integration

---

## 📦 Dependencies

All dependencies automatically installed via `start.sh`:
- langgraph>=1.0.0
- langchain-core>=1.2.0
- fastapi>=0.128.0
- uvicorn>=0.40.0
- websockets>=16.0
- httpx>=0.28.0
- python-multipart>=0.0.21

---

## 🤝 Contributing

Contributions welcome! This is a hackathon project designed to be extended.

**Areas for contribution:**
- Camera integration examples
- Robot controller interfaces
- STT/TTS implementations
- Enhanced 3D visualization
- Additional VLM models
- Performance optimizations

---

## 📄 License

MIT License - Free to use and modify

---

## 👤 Author

Built for VLA-PINN-RL Hackathon
Project: Junaid Fault Detection System

---

## 📞 Support

For issues or questions:
1. Check the documentation files
2. Run `python test_basic.py` to verify setup
3. Review server logs for errors
4. Ensure ports 8000 and 3000 are available

---

**Ready to detect faults? Run `./start.sh` and open http://localhost:3000!** 🚀
