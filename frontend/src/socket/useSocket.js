import { useEffect } from 'react';

import { socketClient } from './socket';

export function useSocket(onMessage, token) {
  useEffect(() => {
    if (token) {
      socketClient.connect(token);
    } else {
      socketClient.disconnect();
    }

    const unsubscribe = onMessage ? socketClient.onMessage(onMessage) : () => {};

    return () => {
      unsubscribe();
    };
  }, [onMessage, token]);

  return {
    enabled: socketClient.enabled,
    disconnect: () => socketClient.disconnect(),
  };
}
