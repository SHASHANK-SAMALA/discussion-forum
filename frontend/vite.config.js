import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    allowedHosts: ['frontend', 'localhost'],
    hmr: {
      protocol: 'wss',
      host: 'localhost',
      clientPort: 443,
      path: '/vite-hmr',
    },
    proxy: {
      '/auth': {
        target: 'http://localhost:80',
        changeOrigin: true,
      },
      '/forum': {
        target: 'http://localhost:80',
        changeOrigin: true,
      },
      '/media': {
        target: 'http://localhost:80',
        changeOrigin: true,
      },
      '/uploads': {
        target: 'http://localhost:80',
        changeOrigin: true,
      },
      '/notification': {
        target: 'http://localhost:80',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:80',
        ws: true,
        changeOrigin: true,
      },
    },
  },
});
