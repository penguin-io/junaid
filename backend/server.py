"""
FastAPI backend server for Junaid fault detection system.
Provides WebSocket for real-time communication and REST API for data.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import asyncio
import json
import base64
from datetime import datetime
import sys
import os

# Add parent directory to path to import junaid_agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.junaid_agent import JunaidAgent
from config import get_config

# Load configuration
try:
    config = get_config()
    print(f"✓ Configuration loaded from config.json")
except Exception as e:
    print(f"⚠ Warning: Could not load config.json: {e}")
    print("Using default values")
    config = None


app = FastAPI(title="Junaid Fault Detection API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
junaid_agent: Optional[JunaidAgent] = None

# Store conversation history
conversation_history: List[dict] = []

# Store current arm state
current_arm_state = {
    "joint_positions": {},
    "gripper_state": "open",
    "last_update": None,
}


class MessageInput(BaseModel):
    """Input message from user."""

    text: str
    mode: str = "text"  # 'text' or 'voice'
    camera_feed: Optional[str] = "front"
    image: Optional[str] = None  # Base64 encoded


class ArmStateUpdate(BaseModel):
    """Update for arm state (servo positions)."""

    joint_positions: dict
    gripper_state: Optional[str] = None


@app.on_event("startup")
async def startup_event():
    """Initialize the Junaid agent on startup."""
    global junaid_agent

    # Use config values if available
    if config:
        print(f"Initializing Junaid agent with config...")
        print(f"  VLM Model: {config.vlm_model}")
        print(f"  TTS Enabled: {config.tts_enabled}")
        junaid_agent = JunaidAgent(config_path="config.json")
    else:
        # Fallback to environment variable or default
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        junaid_agent = JunaidAgent(
            openrouter_api_key=openrouter_api_key, tts_enabled=True
        )

    print("✓ Junaid agent initialized")


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Junaid Fault Detection System API", "version": "1.0.0"}


@app.get("/api/conversation")
async def get_conversation():
    """Get conversation history."""
    return {"conversation": conversation_history}


@app.get("/api/arm-state")
async def get_arm_state():
    """Get current arm state."""
    return current_arm_state


@app.post("/api/arm-state")
async def update_arm_state(state: ArmStateUpdate):
    """Update arm state with new servo positions."""
    global current_arm_state
    current_arm_state["joint_positions"] = state.joint_positions
    if state.gripper_state:
        current_arm_state["gripper_state"] = state.gripper_state
    current_arm_state["last_update"] = datetime.now().isoformat()

    # Broadcast to all WebSocket connections
    await broadcast_arm_state()

    return {"status": "success", "arm_state": current_arm_state}


@app.post("/api/upload-urdf")
async def upload_urdf(file: UploadFile = File(...)):
    """Upload URDF file for digital twin visualization."""
    contents = await file.read()

    # Save URDF file
    urdf_path = f"data/urdf/{file.filename}"
    os.makedirs("data/urdf", exist_ok=True)

    with open(urdf_path, "wb") as f:
        f.write(contents)

    return {"status": "success", "filename": file.filename, "path": urdf_path}


@app.post("/api/message")
async def process_message(message: MessageInput):
    """Process a message from the user."""
    global junaid_agent, conversation_history

    if not junaid_agent:
        return JSONResponse(status_code=500, content={"error": "Agent not initialized"})

    # Add user message to history
    conversation_history.append(
        {
            "role": "user",
            "content": message.text,
            "timestamp": datetime.now().isoformat(),
            "mode": message.mode,
        }
    )

    # Process with agent
    result = await junaid_agent.process_input(
        user_input=message.text,
        image=message.image,
        camera_feed=message.camera_feed or "front",
        mode=message.mode,
    )

    # Extract agent response
    agent_messages = [
        m for m in result.get("messages", []) if hasattr(m, "type") and m.type == "ai"
    ]
    if agent_messages:
        response_text = agent_messages[-1].content
    else:
        response_text = "Processing complete"

    # Add agent response to history
    conversation_history.append(
        {
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now().isoformat(),
            "vision_analysis": result.get("vision_analysis"),
            "arm_status": result.get("arm_status"),
        }
    )

    return {
        "response": response_text,
        "vision_analysis": result.get("vision_analysis"),
        "arm_status": result.get("arm_status"),
    }


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting: {e}")


manager = ConnectionManager()


async def broadcast_arm_state():
    """Broadcast current arm state to all connected clients."""
    await manager.broadcast({"type": "arm_state_update", "data": current_arm_state})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time communication.
    Handles:
    - User messages (text/voice)
    - Camera feed updates
    - Arm state updates
    - Conversation updates
    """
    await manager.connect(websocket)

    try:
        # Send initial state
        await websocket.send_json(
            {
                "type": "init",
                "data": {
                    "conversation": conversation_history[-10:],  # Last 10 messages
                    "arm_state": current_arm_state,
                },
            }
        )

        while True:
            # Receive message from client
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "message":
                # Process user message
                message_data = data.get("data", {})
                message = MessageInput(**message_data)

                if not junaid_agent:
                    await websocket.send_json(
                        {"type": "error", "data": {"message": "Agent not initialized"}}
                    )
                    continue

                # Process with agent
                result = await junaid_agent.process_input(
                    user_input=message.text,
                    image=message.image,
                    camera_feed=message.camera_feed or "front",
                    mode=message.mode,
                )

                # Extract response
                agent_messages = [
                    m
                    for m in result.get("messages", [])
                    if hasattr(m, "type") and m.type == "ai"
                ]
                if agent_messages:
                    response_text = agent_messages[-1].content
                else:
                    response_text = "Processing complete"

                # Update conversation history
                conversation_history.append(
                    {
                        "role": "user",
                        "content": message.text,
                        "timestamp": datetime.now().isoformat(),
                        "mode": message.mode,
                    }
                )

                conversation_history.append(
                    {
                        "role": "assistant",
                        "content": response_text,
                        "timestamp": datetime.now().isoformat(),
                        "vision_analysis": result.get("vision_analysis"),
                        "arm_status": result.get("arm_status"),
                    }
                )

                # Broadcast response
                await manager.broadcast(
                    {
                        "type": "message",
                        "data": {
                            "role": "assistant",
                            "content": response_text,
                            "timestamp": datetime.now().isoformat(),
                            "vision_analysis": result.get("vision_analysis"),
                            "arm_status": result.get("arm_status"),
                        },
                    }
                )

            elif msg_type == "arm_state_update":
                # Update arm state
                state_data = data.get("data", {})
                current_arm_state["joint_positions"] = state_data.get(
                    "joint_positions", {}
                )
                if "gripper_state" in state_data:
                    current_arm_state["gripper_state"] = state_data["gripper_state"]
                current_arm_state["last_update"] = datetime.now().isoformat()

                # Broadcast to all clients
                await broadcast_arm_state()

            elif msg_type == "camera_frame":
                # Broadcast camera frame to all clients
                await manager.broadcast(
                    {"type": "camera_frame", "data": data.get("data")}
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn

    # Get host and port from config
    host = config.backend_host if config else "0.0.0.0"
    port = config.backend_port if config else 8000

    uvicorn.run(app, host=host, port=port)
