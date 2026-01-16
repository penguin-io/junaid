import { createSignal, For, onMount, createEffect } from 'solid-js';
import './ChatPanel.css';

export default function ChatPanel(props) {
  const [inputText, setInputText] = createSignal('');
  const [isRecording, setIsRecording] = createSignal(false);
  let messagesEndRef;

  const scrollToBottom = () => {
    messagesEndRef?.scrollIntoView({ behavior: 'smooth' });
  };

  createEffect(() => {
    if (props.transcript.length > 0) {
      scrollToBottom();
    }
  });

  const handleSend = () => {
    const text = inputText().trim();
    if (text && props.onSendMessage) {
      props.onSendMessage(text);
      setInputText('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleVoiceToggle = () => {
    // Toggle recording state (STT stub for now)
    setIsRecording(!isRecording());
    
    if (!isRecording()) {
      // Started recording
      console.log('Voice recording started');
      // TODO: Implement speech-to-text
    } else {
      // Stopped recording
      console.log('Voice recording stopped');
      // TODO: Process audio and convert to text
    }
  };

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit',
      second: '2-digit'
    });
  };

  return (
    <div class="chat-panel">
      <div class="chat-header">
        <h3>Conversation</h3>
        <span class="message-count">{props.transcript.length} messages</span>
      </div>
      
      <div class="chat-messages">
        <For each={props.transcript}>
          {(message) => (
            <div class={`message ${message.sender}`}>
              <div class="message-header">
                <span class="message-sender">
                  {message.sender === 'user' ? 'You' : 'Junaid Agent'}
                </span>
                <span class="message-time">{formatTimestamp(message.timestamp)}</span>
              </div>
              <div class="message-content">
                {message.text}
              </div>
              {message.analysis && (
                <div class="message-analysis">
                  <div class="analysis-header">Vision Analysis</div>
                  <div class="analysis-content">
                    <div class="analysis-section">
                      <strong>Objects Detected:</strong>
                      <ul>
                        <For each={message.analysis.objects_detected}>
                          {(obj) => <li>{obj}</li>}
                        </For>
                      </ul>
                    </div>
                    <div class="analysis-section">
                      <strong>Defects:</strong>
                      <ul>
                        <For each={message.analysis.defects}>
                          {(defect) => (
                            <li>
                              <span class={`severity-${defect.severity}`}>
                                {defect.type}
                              </span>
                              : {defect.description}
                              {defect.location && ` (${defect.location})`}
                            </li>
                          )}
                        </For>
                      </ul>
                    </div>
                    {message.analysis.confidence_score && (
                      <div class="analysis-section">
                        <strong>Confidence:</strong> {(message.analysis.confidence_score * 100).toFixed(1)}%
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </For>
        <div ref={messagesEndRef}></div>
      </div>

      <div class="chat-input-container">
        <textarea
          class="chat-input"
          placeholder="Type your message or use voice input..."
          value={inputText()}
          onInput={(e) => setInputText(e.target.value)}
          onKeyPress={handleKeyPress}
          rows="2"
        />
        <div class="chat-actions">
          <button
            class={`voice-button ${isRecording() ? 'recording' : ''}`}
            onClick={handleVoiceToggle}
            title={isRecording() ? 'Stop recording' : 'Start voice recording'}
          >
            <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
              <path d="M10 12c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2s-2 .9-2 2v4c0 1.1.9 2 2 2z"/>
              <path d="M14 8h-1v2c0 1.7-1.3 3-3 3s-3-1.3-3-3V8H6v2c0 2.1 1.5 3.8 3.5 4.2V16h1v-1.8c2-.4 3.5-2.1 3.5-4.2V8z"/>
            </svg>
            {isRecording() && <span class="recording-pulse"></span>}
          </button>
          <button
            class="send-button"
            onClick={handleSend}
            disabled={!inputText().trim()}
          >
            Send
            <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
              <path d="M15 8L1 1l3.5 7L1 15z"/>
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
