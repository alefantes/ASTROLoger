#!/usr/bin/env bash
set -euo pipefail

pause_before_exit() {
  local status=$?
  trap - EXIT
  if [ -n "${TMP_DIR:-}" ] && [ -d "${TMP_DIR}" ]; then
    rm -rf "${TMP_DIR}"
  fi
  if [ -t 0 ]; then
    echo
    read -r -p "Нажмите Enter, чтобы закрыть окно..."
  fi
  exit "${status}"
}
trap pause_before_exit EXIT

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SOURCE_DIR="${ROOT_DIR}/plugins_external"
RELEASE_DIR="${ROOT_DIR}/releases/plugins_external"
FRONTEND_DIR="${ROOT_DIR}/frontend"

if [ ! -d "${SOURCE_DIR}" ]; then
  echo "External plugin source directory was not found: ${SOURCE_DIR}" >&2
  exit 1
fi
if [ ! -d "${FRONTEND_DIR}/node_modules" ]; then
  echo "Frontend dependencies were not found. Run npm --prefix frontend ci first." >&2
  exit 1
fi

PLUGIN_DIRS=()
if [ "$#" -gt 0 ]; then
  for PLUGIN_NAME in "$@"; do
    if [ -z "${PLUGIN_NAME}" ] || [ "${PLUGIN_NAME}" = "." ] || [ "${PLUGIN_NAME}" = ".." ] || [[ "${PLUGIN_NAME}" == */* ]]; then
      echo "Invalid external plugin folder name: ${PLUGIN_NAME}" >&2
      exit 1
    fi
    PLUGIN_DIR="${SOURCE_DIR}/${PLUGIN_NAME}"
    if [ ! -d "${PLUGIN_DIR}" ]; then
      echo "Selected external plugin directory was not found: ${PLUGIN_DIR}" >&2
      exit 1
    fi
    PLUGIN_DIRS+=("${PLUGIN_DIR}")
  done
else
  for plugin_dir in "${SOURCE_DIR}"/*/; do
    [ -d "${plugin_dir}" ] || continue
    PLUGIN_NAME="$(basename "${plugin_dir%/}")"
    [ "${PLUGIN_NAME}" = "backup" ] && continue
    PLUGIN_DIRS+=("${plugin_dir%/}")
  done
fi

if [ "${#PLUGIN_DIRS[@]}" -eq 0 ]; then
  echo "No external plugins found in ${SOURCE_DIR}."
  exit 0
fi

TMP_DIR="$(mktemp -d "${FRONTEND_DIR}/.plugin-build.XXXXXX")"
mkdir -p "${RELEASE_DIR}"

for PLUGIN_SOURCE in "${PLUGIN_DIRS[@]}"; do
  PLUGIN_NAME="$(basename "${PLUGIN_SOURCE}")"
  MANIFEST="${PLUGIN_SOURCE}/manifest.json"
  BACKEND_DIR="${PLUGIN_SOURCE}/backend"
  PLUGIN_OUTPUT="${RELEASE_DIR}/${PLUGIN_NAME}"
  PLUGIN_BUILD_OUTPUT="${TMP_DIR}/${PLUGIN_NAME}.package"

  for required_file in "${MANIFEST}" "${BACKEND_DIR}/plugin.py" "${PLUGIN_SOURCE}/frontend/PluginComponent.vue"; do
    if [ ! -f "${required_file}" ]; then
      echo "Plugin ${PLUGIN_NAME} is missing required file: ${required_file#"${PLUGIN_SOURCE}"/}" >&2
      exit 1
    fi
  done

  mkdir -p "${PLUGIN_BUILD_OUTPUT}/backend" "${PLUGIN_BUILD_OUTPUT}/frontend"
  cp -R "${BACKEND_DIR}/." "${PLUGIN_BUILD_OUTPUT}/backend/"
  find "${PLUGIN_BUILD_OUTPUT}/backend" -name '__pycache__' -type d -prune -exec rm -rf {} +

  (
    cd "${FRONTEND_DIR}"
    PLUGIN_NAME="${PLUGIN_NAME}" MANIFEST_PATH="${MANIFEST}" PLUGIN_SOURCE="${PLUGIN_SOURCE}" PLUGIN_OUTPUT="${PLUGIN_BUILD_OUTPUT}" TMP_DIR="${TMP_DIR}" FRONTEND_DIR="${FRONTEND_DIR}" node --input-type=module <<'NODE'
import fs from 'node:fs'
import path from 'node:path'
import vue from '@vitejs/plugin-vue'
import { build } from 'vite'

const { PLUGIN_NAME, MANIFEST_PATH, PLUGIN_SOURCE, PLUGIN_OUTPUT, TMP_DIR, FRONTEND_DIR } = process.env
const sourceManifest = JSON.parse(fs.readFileSync(MANIFEST_PATH, 'utf8'))
if (!sourceManifest.name || !sourceManifest.version) throw new Error('Plugin manifest must define name and version')
if (sourceManifest.name !== PLUGIN_NAME) {
  throw new Error(`Folder name '${PLUGIN_NAME}' must match manifest name '${sourceManifest.name}'`)
}

const sourceFrontend = sourceManifest.frontend || {}
const mounts = Array.isArray(sourceFrontend.mounts) ? sourceFrontend.mounts : []
const componentFile = mounts.find((mount) => typeof mount?.component === 'string')?.component || 'PluginComponent.vue'
const frontendRoot = path.resolve(PLUGIN_SOURCE, 'frontend')
const componentPath = path.resolve(frontendRoot, componentFile)
if (!componentPath.startsWith(`${frontendRoot}${path.sep}`) || !fs.existsSync(componentPath) || !fs.statSync(componentPath).isFile()) {
  throw new Error(`Frontend component not found or invalid: ${componentPath}`)
}

const settingsConfig = sourceManifest.settings && typeof sourceManifest.settings === 'object'
  ? sourceManifest.settings
  : null
const settingsComponentFile = typeof settingsConfig?.component === 'string' ? settingsConfig.component : null
const settingsComponentPath = settingsComponentFile ? path.resolve(frontendRoot, settingsComponentFile) : null
if (settingsComponentPath && (
  !settingsComponentPath.startsWith(`${frontendRoot}${path.sep}`) ||
  !fs.existsSync(settingsComponentPath) ||
  !fs.statSync(settingsComponentPath).isFile()
)) {
  throw new Error(`Plugin settings component not found or invalid: ${settingsComponentPath}`)
}
if (settingsComponentPath && settingsComponentPath !== componentPath) {
  throw new Error('Plugin settings must be implemented in the primary frontend component; separate settings views are not supported')
}

const componentGlobal = `AstrologerPlugin_${sourceManifest.name.replace(/[^A-Za-z0-9_$]/g, '_')}`
const entryPath = path.join(TMP_DIR, `${PLUGIN_NAME}.entry.js`)
const entrySource = [
  `import PluginComponent from ${JSON.stringify(componentPath)}`,
  'export default PluginComponent',
  ''
].join('\n')
fs.writeFileSync(entryPath, entrySource)

const packageJson = JSON.parse(fs.readFileSync(path.join(FRONTEND_DIR, 'package.json'), 'utf8'))
const packageNames = Object.keys({ ...(packageJson.dependencies || {}), ...(packageJson.devDependencies || {}) })
const sharedRuntimeGlobals = {
  vue: 'vue',
  'vue-i18n': 'vueI18n',
  pinia: 'pinia',
  'vue-router': 'vueRouter',
  vuetify: 'vuetify',
  'vuetify/components': 'vuetifyComponents',
  'vuetify/directives': 'vuetifyDirectives'
}
const sharedRuntimePackages = Object.keys(sharedRuntimeGlobals)
const sharedRuntimeGlobalExpressions = Object.fromEntries(
  Object.entries(sharedRuntimeGlobals).map(([name, key]) => [
    name,
    `globalThis.__ASTROLOGER_PLUGIN_RUNTIME__.${key}`
  ])
)
await build({
  configFile: false,
  root: FRONTEND_DIR,
  publicDir: false,
  plugins: [vue()],
  resolve: {
    dedupe: packageNames,
    alias: { '@': path.resolve(FRONTEND_DIR, 'src') }
  },
  define: { 'process.env.NODE_ENV': JSON.stringify('production') },
  build: {
    lib: { entry: entryPath, formats: ['iife'], name: componentGlobal, fileName: () => 'plugin.js' },
    outDir: path.join(PLUGIN_OUTPUT, 'frontend'),
    emptyOutDir: true,
    cssCodeSplit: false,
    rollupOptions: {
      external: (id) => sharedRuntimePackages.includes(id),
      output: {
        codeSplitting: false,
        globals: sharedRuntimeGlobalExpressions,
        assetFileNames: (asset) => asset.name?.endsWith('.css')
          ? 'plugin.css'
          : 'assets/[name]-[hash][extname]'
      }
    }
  }
})

const bundlePath = path.join(PLUGIN_OUTPUT, 'frontend', 'plugin.js')
const bundleSource = fs.readFileSync(bundlePath, 'utf8')
if (/\bprocess\.env\b/.test(bundleSource)) {
  throw new Error('Compiled plugin still references process.env and cannot run directly in a browser')
}
if (/PluginComponent\.vue/i.test(bundleSource)) {
  throw new Error('Compiled plugin still references the Vue source component')
}
if (/\bimport\s*\(/.test(bundleSource) || /^\s*import\s/m.test(bundleSource)) {
  throw new Error('Compiled plugin must not contain unresolved browser module imports')
}

const releaseManifest = structuredClone(sourceManifest)
releaseManifest.frontend = releaseManifest.frontend || {}
releaseManifest.frontend.bundle = 'frontend/plugin.js'
releaseManifest.frontend.component_global = componentGlobal
releaseManifest.frontend.styles = ['frontend/plugin.css']
delete releaseManifest.frontend.component_tag
delete releaseManifest.frontend.component
for (const mount of releaseManifest.frontend.mounts || []) {
  if (mount && typeof mount === 'object') delete mount.component
}
if (/\.vue\b/i.test(JSON.stringify(releaseManifest.frontend))) {
  throw new Error('Production plugin manifest must not reference Vue component source files')
}
if (settingsConfig) {
  // The settings UI is mounted from the main plugin bundle. Keep a non-empty
  // manifest marker so the backend can advertise settings without a second bundle.
  releaseManifest.settings = { use_frontend_component: true }
}
fs.writeFileSync(path.join(PLUGIN_OUTPUT, 'manifest.json'), JSON.stringify(releaseManifest, null, 2) + '\n')
NODE
  )

  rm -rf "${PLUGIN_OUTPUT}"
  mv "${PLUGIN_BUILD_OUTPUT}" "${PLUGIN_OUTPUT}"
  echo "Built ${PLUGIN_NAME} -> ${PLUGIN_OUTPUT}"
done

echo "External production plugins are ready in: ${RELEASE_DIR}"
