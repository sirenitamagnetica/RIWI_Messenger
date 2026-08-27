import { api, getStoredTokens } from "./api.js";

const WS_BASE_URL = api.baseUrl.replace(/^http/, "ws");

export function connectChannelSocket(channelId, { onMessage, onOpen, onClose } = {}) {
  const tokens = getStoredTokens();
  if (!tokens?.access_token) return { close: () => {} };

  let closedByCaller = false;
  let socket;
  let retryDelay = 1000;

  const open = () => {
    socket = new WebSocket(`${WS_BASE_URL}/ws/channels/${channelId}?token=${tokens.access_token}`);

    socket.onopen = () => {
      retryDelay = 1000;
      onOpen?.();
    };

    socket.onmessage = (event) => {
      try {
        onMessage?.(JSON.parse(event.data));
      } catch {
        // Ignora frames que no sean JSON válido
      }
    };

    socket.onclose = () => {
      onClose?.();
      if (!closedByCaller) {
        setTimeout(open, retryDelay);
        retryDelay = Math.min(retryDelay * 2, 15000);
      }
    };
  };

  open();

  return {
    close: () => {
      closedByCaller = true;
      socket?.close();
    },
  };
}
