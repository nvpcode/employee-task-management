import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'

// Khi chạy `npm run dev`, chuyển tiếp /api sang backend để frontend và API cùng origin (cookie + CSRF hoạt động
// giống production, không cần CORS). Đổi đích bằng biến môi trường VITE_API_PROXY_TARGET nếu backend chạy chỗ khác.
const apiTarget = process.env.VITE_API_PROXY_TARGET ?? 'http://localhost:8000'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    port: 5173,
    proxy: { '/api': { target: apiTarget, changeOrigin: true } },
  },
})
