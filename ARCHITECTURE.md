# Junaid System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Web Browser (Frontend)                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                     index.html + app.js                           │   │
│  │                                                                    │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────────────────────┐ │   │
│  │  │   Camera    │  │   Camera    │  │       Camera             │ │   │
│  │  │   Gripper   │  │    Front    │  │        Side              │ │   │
│  │  └─────────────┘  └─────────────┘  └──────────────────────────┘ │   │
│  │                                                                    │   │
│  │  ┌───────────────────────────────────────────────────────────┐   │   │
│  │  │              Digital Twin Canvas                          │   │   │
│  │  │         (URDF-based Arm Visualization)                    │   │   │
│  │  └───────────────────────────────────────────────────────────┘   │   │
│  │                                                                    │   │
│  │  ┌───────────────────────────────────────────────────────────┐   │   │
│  │  │           Communication Transcript                        │   │   │
│  │  │  • User messages                                          │   │   │
│  │  │  • Junaid responses                                       │   │   │
│  │  │  • Vision analysis results                                │   │   │
│  │  └───────────────────────────────────────────────────────────┘   │   │
│  │                                                                    │   │
│  │  [Text Input Box] [Send] [🎤 Voice]                               │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└────────────────────────────┬─────────────────────────────────────────────┘
                             │
                             │ WebSocket (ws://localhost:8000/ws)
                             │ REST API (http://localhost:8000/api)
                             │
┌────────────────────────────▼─────────────────────────────────────────────┐
│                      Backend Server (FastAPI)                             │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                        server.py                                  │   │
│  │                                                                    │   │
│  │  • WebSocket Manager                                              │   │
│  │  • REST API Endpoints                                             │   │
│  │  • Conversation History                                           │   │
│  │  • Arm State Management                                           │   │
│  │  • URDF File Handling                                             │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└───────────────────────────┼──────────────────────────────────────────────┘
                            │
                            │ Python API Calls
                            │
┌───────────────────────────▼──────────────────────────────────────────────┐
│                   Junaid Agent (LangGraph)                                │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                     junaid_agent.py                               │   │
│  │                                                                    │   │
│  │  ┌────────────────────────────────────────────────────────────┐  │   │
│  │  │            Main Coordinator Node                           │  │   │
│  │  │  • Receives user input                                     │  │   │
│  │  │  • Analyzes intent                                         │  │   │
│  │  │  • Routes to appropriate sub-node                          │  │   │
│  │  │  • Manages conversation state                              │  │   │
│  │  │  • Handles voice output (TTS)                              │  │   │
│  │  └───────┬──────────────────────────────────────────┬─────────┘  │   │
│  │          │                                           │             │   │
│  │          │                                           │             │   │
│  │  ┌───────▼────────────────────┐         ┌──────────▼──────────┐  │   │
│  │  │ Computer Vision Node       │         │  Robotic Arm Node   │  │   │
│  │  │                            │         │                     │  │   │
│  │  │ • Receives camera image    │         │ • Receives command  │  │   │
│  │  │ • Calls OpenRouter VLM API │         │ • Parses action     │  │   │
│  │  │ • Analyzes for defects     │         │ • Executes movement │  │   │
│  │  │ • Returns analysis         │         │ • Updates status    │  │   │
│  │  └────────────────────────────┘         └─────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└───────────────────────────┬──────────────────────────────────────────────┘
                            │
                            │
         ┌──────────────────┴─────────────────────┐
         │                                        │
         │                                        │
┌────────▼──────────┐                   ┌────────▼──────────┐
│  OpenRouter API   │                   │  External Robot   │
│                   │                   │   Control System  │
│  • Gemma 3 VLM    │                   │                   │
│  • Fault Detection│                   │  • Servo Control  │
│  • Image Analysis │                   │  • Camera Feeds   │
└───────────────────┘                   │  • URDF Model     │
                                        └───────────────────┘

═══════════════════════════════════════════════════════════════════════════
                            Data Flow
═══════════════════════════════════════════════════════════════════════════

User Input Flow:
1. User types/speaks command → Frontend
2. Frontend sends via WebSocket → Backend
3. Backend calls → Junaid Agent
4. Agent routes to → Computer Vision OR Robotic Arm Node
5. Results flow back → Backend → Frontend → Display

Camera Feed Flow:
Robot Camera → Base64 Encode → WebSocket → Frontend Canvas → Display

Arm State Flow:
Robot Controller → POST /api/arm-state → Backend → WebSocket Broadcast
→ Frontend → Digital Twin Update

Vision Analysis Flow:
Camera Image → Agent Vision Node → OpenRouter API → Gemma 3 VLM
→ Analysis Result → Backend → Frontend Transcript
```

## Key Components

### Frontend (Port 3000)
- **Purpose**: User interface for interacting with Junaid
- **Tech**: HTML5, CSS3, JavaScript, Canvas API, WebSocket
- **Features**: Live camera feeds, transcript, digital twin, voice/text input

### Backend (Port 8000)
- **Purpose**: API server and WebSocket hub
- **Tech**: FastAPI, WebSocket, Python 3.12+
- **Features**: REST endpoints, real-time broadcasting, state management

### Agent (LangGraph)
- **Purpose**: Core intelligence and orchestration
- **Tech**: LangGraph, LangChain Core, OpenRouter API
- **Features**: Multi-node routing, VLM integration, state persistence

### External Systems
- **OpenRouter**: VLM API for visual fault detection
- **Robot Controller**: Physical/simulated robot control system
- **Camera System**: Multi-angle component inspection cameras

## Communication Protocols

### WebSocket Messages
```javascript
// Client → Server
{
  "type": "message",
  "data": {
    "text": "inspect component",
    "mode": "text",
    "camera_feed": "front",
    "image": "base64..."
  }
}

// Server → Client
{
  "type": "message",
  "data": {
    "role": "assistant",
    "content": "Analysis complete...",
    "vision_analysis": "...",
    "arm_status": {...}
  }
}
```

### REST API
- `POST /api/message` - Send message to Junaid
- `GET /api/conversation` - Get chat history
- `POST /api/arm-state` - Update robot arm state
- `GET /api/arm-state` - Get current arm state
- `POST /api/upload-urdf` - Upload robot URDF file

## State Management

```python
JunaidState {
    messages: List[Message]          # Conversation history
    current_image: str              # Latest camera frame
    camera_feed: str                # Active camera (gripper/front/side)
    vision_analysis: str            # VLM analysis results
    arm_command: str                # Current arm command
    arm_status: dict                # Joint positions, gripper state
    next_action: str                # Routing decision
    conversation_mode: str          # 'voice' or 'text'
    user_input: str                 # Latest user input
}
```
