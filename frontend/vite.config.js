import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import fs from 'fs'
import path from 'path'

const frontendDir = import.meta.dirname

const frontendPkg = JSON.parse(
  fs.readFileSync(path.resolve(frontendDir, 'package.json'), 'utf-8')
)

const dependencyAliases = Object.fromEntries(
  Object.keys({
    ...(frontendPkg.dependencies || {}),
    ...(frontendPkg.devDependencies || {})
  })
  .filter(name => ![
    'vite',
    'vuetify',
    'maplibre-gl',
    '@maplibre/maplibre-gl-leaflet'
  ].includes(name))
    .sort()
    .map((name) => [name, path.resolve(frontendDir, 'node_modules', name)])
)

const pluginsDir = path.resolve(frontendDir, '../plugins')
const maplibreDistDir = path.resolve(frontendDir, 'node_modules', 'maplibre-gl', 'dist')

function maplibreWorkerAssets() {
  return {
    name: 'maplibre-worker-assets',
    apply: 'build',
    generateBundle() {
      for (const fileName of ['maplibre-gl-worker.mjs', 'maplibre-gl-shared.mjs']) {
        this.emitFile({
          type: 'asset',
          fileName: `assets/${fileName}`,
          source: fs.readFileSync(path.resolve(maplibreDistDir, fileName))
        })
      }
    }
  }
}

export default defineConfig({
  plugins: [vue(), maplibreWorkerAssets()],
  optimizeDeps: {
    exclude: ['maplibre-gl', '@maplibre/maplibre-gl-leaflet']
  },
  server: {
    port: 5173,
    fs: {
      allow: [path.resolve(frontendDir), pluginsDir]
    },
    proxy: {
      '/api': process.env.VITE_API_TARGET || 'http://localhost:8000',
      '/uploads': process.env.VITE_API_TARGET || 'http://localhost:8000'
    }
  },
  resolve: {
    dedupe: ['vuetify'],
    alias: {
      '@': path.resolve(frontendDir, 'src'),
      '#plugins': pluginsDir,
      '#modules': pluginsDir,
      ...dependencyAliases
    }
  }
})
