import { createSignal, createEffect, For } from 'solid-js';
import './StatusBar.css';

export default function StatusBar(props) {
  const [currentTime, setCurrentTime] = createSignal(new Date());

  // Update time every second
  const timeInterval = setInterval(() => {
    setCurrentTime(new Date());
  }, 1000);

  const formatTime = (date) => {
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  const formatJointAngle = (radians) => {
    return `${(radians * 180 / Math.PI).toFixed(1)}°`;
  };

  const getConnectionStatus = () => {
    return props.isConnected ? 'connected' : 'disconnected';
  };

  const getConnectionLabel = () => {
    return props.isConnected ? 'Connected' : 'Disconnected';
  };

  return (
    <div class="status-bar">
      <div class="status-section">
        <div class={`status-indicator ${getConnectionStatus()}`}>
          <span class="status-dot"></span>
          <span class="status-label">{getConnectionLabel()}</span>
        </div>
      </div>

      {props.armState && (
        <>
          <div class="status-section joints">
            <span class="section-title">Joint Positions:</span>
            <div class="joint-values">
              <For each={props.armState.joint_positions || []}>
                {(position, index) => (
                  <span class="joint-value">
                    J{index() + 1}: {formatJointAngle(position)}
                  </span>
                )}
              </For>
            </div>
          </div>

          <div class="status-section gripper">
            <span class="section-title">Gripper:</span>
            <span class={`gripper-state ${props.armState.gripper_open ? 'open' : 'closed'}`}>
              {props.armState.gripper_open ? 'Open' : 'Closed'}
            </span>
          </div>
        </>
      )}

      <div class="status-section timestamp">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
          <path d="M8 1a7 7 0 100 14A7 7 0 008 1zm0 13A6 6 0 118 2a6 6 0 010 12z"/>
          <path d="M8 4v4.5l3 1.5-.5 1-3.5-1.75V4h1z"/>
        </svg>
        <span>{formatTime(currentTime())}</span>
      </div>
    </div>
  );
}
