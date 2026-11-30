import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Dev only: the built UI is served by the backend, so keep the API paths
  // same-origin here too and let Vite forward them.
  server: { proxy: { '/api': 'http://localhost:8000' } },
})
