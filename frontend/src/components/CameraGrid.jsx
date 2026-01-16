import { For } from 'solid-js';
import './CameraGrid.css';

function CameraGrid(props) {
  const cameras = [
    { id: 'gripper', label: 'Gripper Camera' },
    { id: 'front', label: 'Front Camera' },
    { id: 'side', label: 'Side Camera' }
  ];

  return (
    <div class="camera-grid">
      <div class="panel-header">
        <h2>Camera Feeds</h2>
      </div>
      <div class="camera-container">
        <For each={cameras}>
          {(camera) => (
            <div class="camera-feed">
              <div class="camera-label">{camera.label}</div>
              <div class="camera-view">
                {props.feeds?.[camera.id] ? (
                  <img src={props.feeds[camera.id]} alt={camera.label} />
                ) : (
                  <div class="camera-placeholder">
                    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                      <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
                      <circle cx="12" cy="13" r="4"></circle>
                    </svg>
                    <span>No Signal</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </For>
      </div>
    </div>
  );
}

export default CameraGrid;
