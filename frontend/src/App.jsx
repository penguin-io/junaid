import { createSignal, onMount, onCleanup } from 'solid-js';
import Header from './components/Header';
import CameraGrid from './components/CameraGrid';
import DigitalTwin from './components/DigitalTwin';
import ChatPanel from './components/ChatPanel';
import StatusBar from './components/StatusBar';
import { WebSocketService } from './services/websocket';
import './App.css';

function App() {
  const [connected, setConnected] = createSignal(false);
  const [messages, setMessages] = createSignal([]);
  const [armState, setArmState] = createSignal(null);
  const [cameraFeeds, setCameraFeeds] = createSignal({
    gripper: null,
    front: null,
    side: null
  });

  let ws;

  onMount(() => {
    // Initialize WebSocket connection
    ws = new WebSocketService('ws://localhost:8000/ws');
    
    ws.on('open', () => {
      console.log('Connected to Junaid');
      setConnected(true);
    });

    ws.on('close', () => {
      console.log('Disconnected from Junaid');
      setConnected(false);
    });

    ws.on('message', (data) => {
      handleWebSocketMessage(data);
    });

    ws.connect();
  });

  onCleanup(() => {
    if (ws) {
      ws.disconnect();
    }
  });

  const handleWebSocketMessage = (data) => {
    console.log('WS Message:', data);

    switch (data.type) {
      case 'init':
        if (data.data.conversation) {
          setMessages(data.data.conversation);
        }
        if (data.data.arm_state) {
          setArmState(data.data.arm_state);
        }
        break;

      case 'message':
        setMessages((prev) => [...prev, data.data]);
        break;

      case 'arm_state_update':
        setArmState(data.data);
        break;

      case 'camera_frame':
        setCameraFeeds((prev) => ({
          ...prev,
          [data.data.camera]: data.data.image
        }));
        break;
    }
  };

  const sendMessage = (text, image = null, cameraFeed = 'front') => {
    if (ws) {
      ws.send({
        type: 'message',
        data: {
          text,
          mode: 'text',
          camera_feed: cameraFeed,
          image
        }
      });

      // Optimistically add user message
      setMessages((prev) => [
        ...prev,
        {
          sender: 'user',
          text: text,
          timestamp: Date.now()
        }
      ]);
    }
  };

  return (
    <div class="app">
      <Header connected={connected()} />
      
      <div class="main-content">
        <div class="left-panel">
          <CameraGrid feeds={cameraFeeds()} />
          <DigitalTwin armState={armState()} />
        </div>

        <div class="right-panel">
          <ChatPanel
            transcript={messages()}
            onSendMessage={sendMessage}
          />
        </div>
      </div>

      <StatusBar isConnected={connected()} armState={armState()} />
    </div>
  );
}

export default App;
