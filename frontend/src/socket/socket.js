import { FEATURES, WS_URL } from '../utils/constants';

class SocketClient {
  constructor() {
    this.ws = null;
    this.token = null;
    this.handlers = new Set();
    this.enabled = FEATURES.ENABLE_WEBSOCKET;
    this.reconnectTimer = null;
    this.pingTimer = null;
    this.retryCount = 0;
    this.maxRetries = 12;
    this.manualClose = false;
  }

  connect(token) {
    if (!this.enabled) {
      return;
    }

    const nextToken = token || '';
    if (this.ws && this.token === nextToken) {
      return;
    }

    this.token = nextToken;
    this.manualClose = false;
    this.#clearReconnect();
    this.#clearPing();

    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }

    this.#open();
  }

  #open() {
    const token = this.token || '';
    if (this.manualClose) {
      return;
    }

    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const endpoint = `${protocol}://${window.location.host}${WS_URL}?token=${encodeURIComponent(token)}`;
    console.log(`[WS] Connecting to: ${endpoint.split('?')[0]}?token=${token ? 'present' : 'empty'}`);
    this.ws = new WebSocket(endpoint);

    this.ws.onopen = () => {
      console.log('[✅ WS] Connected, retryCount reset to 0');
      this.retryCount = 0;
      this.#startPing();
    };

    this.ws.onmessage = (event) => {
      let payload = event.data;
      try {
        payload = JSON.parse(event.data);
      } catch {
        payload = event.data;
      }

      console.log('[📨 WS] Raw message:', event.data);
      this.handlers.forEach((handler) => handler(payload));
    };

    this.ws.onclose = () => {
      console.log('[❌ WS] Connection closed');
      this.#clearPing();
      this.ws = null;
      if (!this.manualClose) {
        this.#scheduleReconnect();
      }
    };

    this.ws.onerror = (error) => {
      console.log('[⚠️ WS] Error:', error);
      this.ws?.close();
    };
  }

  disconnect() {
    this.manualClose = true;
    this.#clearReconnect();
    this.#clearPing();
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  onMessage(handler) {
    this.handlers.add(handler);
    return () => {
      this.handlers.delete(handler);
    };
  }

  #scheduleReconnect() {
    if (this.retryCount >= this.maxRetries) {
      return;
    }
    const delay = Math.min(1000 * 2 ** this.retryCount, 15000);
    this.retryCount += 1;
    this.#clearReconnect();
    this.reconnectTimer = window.setTimeout(() => {
      this.#open();
    }, delay);
  }

  #startPing() {
    this.#clearPing();
    this.pingTimer = window.setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.ws.send('ping');
      }
    }, 25000);
  }

  #clearReconnect() {
    if (this.reconnectTimer) {
      window.clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
  }

  #clearPing() {
    if (this.pingTimer) {
      window.clearInterval(this.pingTimer);
      this.pingTimer = null;
    }
  }
}

export const socketClient = new SocketClient();
