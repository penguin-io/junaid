import './Header.css';

function Header(props) {
  return (
    <header class="header">
      <div class="header-content">
        <div class="header-left">
          <div class="logo">
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
              <rect width="32" height="32" rx="4" fill="var(--cds-interactive-01)"/>
              <path d="M8 16L14 10L20 16L14 22L8 16Z" fill="white"/>
              <path d="M14 10L20 16L24 12" stroke="white" stroke-width="2"/>
            </svg>
            <span class="logo-text">Junaid</span>
          </div>
          <span class="subtitle">Fault Detection System</span>
        </div>

        <div class="header-right">
          <div class="status-indicator">
            <div class={`status-dot ${props.connected ? 'connected' : 'disconnected'}`} />
            <span class="status-text">
              {props.connected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}

export default Header;
