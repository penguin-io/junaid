# Junaid Quickstart Guide

Get up and running with Junaid in 5 minutes!

## Quick Setup

```bash
# 1. Navigate to project directory
cd /home/astroanax/dev/vla-pinn-rl/hackathon/junaid

# 2. Run the start script
./start.sh
```

That's it! The system will:
- Create and activate a virtual environment
- Install all dependencies
- Start the backend server on port 8000
- Start the frontend server on port 3000

## Access the Interface

Open your browser and navigate to:
- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs (FastAPI automatic docs)

## Quick Test

Once the interface is loaded:

1. **Test Text Communication**:
   - Type: "Hello Junaid"
   - Press Enter or click Send
   - You should see Junaid's response in the transcript

2. **Test Vision Analysis**:
   - Type: "Please inspect this component for defects"
   - Junaid will analyze the current camera feed
   - Results will appear in the transcript

3. **Test Arm Control**:
   - Type: "Pick up the component"
   - The digital twin will update with arm movements
   - Arm status will be displayed below the canvas

## Manual Setup (Alternative)

If you prefer to run components separately:

### Terminal 1 - Backend
```bash
source .venv/bin/activate
cd backend
python server.py
```

### Terminal 2 - Frontend
```bash
cd frontend
python serve.py
```

### Terminal 3 - Robot Simulation (Optional)
```bash
source .venv/bin/activate
python examples/robot_control.py simulate
```

## Integration with Your Robot

### 1. Send Camera Frames

```python
import requests
import base64

# Capture image from your camera
with open("image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# Send to Junaid for analysis
requests.post("http://localhost:8000/api/message", json={
    "text": "inspect component",
    "mode": "text",
    "camera_feed": "front",
    "image": f"data:image/jpeg;base64,{image_data}"
})
```

### 2. Update Arm State

```python
import requests

# Update from your robot controller
requests.post("http://localhost:8000/api/arm-state", json={
    "joint_positions": {
        "shoulder": 0.5,
        "elbow": 1.2,
        "wrist": -0.3
    },
    "gripper_state": "open"
})
```

### 3. Upload URDF

Use the web interface "Upload URDF" button or:

```python
import requests

files = {"file": open("robot.urdf", "rb")}
requests.post("http://localhost:8000/api/upload-urdf", files=files)
```

## Troubleshooting

**Can't connect to WebSocket?**
```bash
# Check if backend is running
curl http://localhost:8000

# Should return: {"message":"Junaid Fault Detection System API","version":"1.0.0"}
```

**Dependencies not installing?**
```bash
# Manually install
uv pip install langgraph langchain-core fastapi uvicorn websockets httpx python-multipart
```

**Frontend not loading?**
```bash
# Use alternative server
cd frontend
python -m http.server 3000
```

## Next Steps

- Check out the full [README.md](README.md) for detailed documentation
- See [examples/robot_control.py](examples/robot_control.py) for robot integration
- Customize the agent in [agent/junaid_agent.py](agent/junaid_agent.py)
- Modify the UI in [frontend/index.html](frontend/index.html) and [frontend/app.js](frontend/app.js)

## Support

If you encounter issues:
1. Run `python test_basic.py` to verify setup
2. Check logs in the terminal where servers are running
3. Ensure ports 8000 and 3000 are available

Happy fault detecting! 🤖
