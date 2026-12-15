import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// vibration_isolator: локальный сервер фронтенда всегда на 3000 порту.
// Прокси /api → бэкенд FastAPI (понадобится в следующих лабораторных; в ЛР-5 данные только из mock).
export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1", // слушаем IPv4, чтобы адрес открывался в любом браузере
    port: 3000,
    strictPort: true,
    proxy: {
      "/api": { target: "http://127.0.0.1:8001", changeOrigin: true },
    },
  },
});
