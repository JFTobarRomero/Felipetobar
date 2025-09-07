import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    // ✅ corregido: antes apuntaba a main.jsx
    entries: ['src/main.tsx'],
  },
  resolve: {
    alias: {
      '@': '/src',
    },
  },
})
