import { defineConfig } from 'vite'
export default defineConfig({
  build: { target: 'es2022', chunkSizeWarningLimit: 1200, assetsInlineLimit: 0 },
  // models and thumbnails are cached for a year; bump this when they are rebuilt
  define: { 'import.meta.env.VITE_VER': JSON.stringify(process.env.npm_package_version || '1') },
})
