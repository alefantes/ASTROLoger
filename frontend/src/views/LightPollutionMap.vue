<!--ASTROLoger\frontend\src\views\LightPollutionMap.vue-->

<template>
  <v-container fluid class="pa-0 light-map-view" style="height: calc(100vh - 64px);">
    <v-row no-gutters style="height: 100%;">
      <v-col cols="12" style="height: 100%;">
        <div id="map-container" style="height: 100%; width: 100%;">
          <l-map
            ref="map"
            :zoom="zoom"
            :center="center"
            :bounds="bounds"
            :max-bounds="rasterBounds"
            :max-bounds-viscosity="1.0"
            :min-zoom="2"
            :world-copy-jump="false"
            :use-global-leaflet="false"
            :attribution-control="true"
            style="height: 100%; width: 100%;"
            @ready="onMapReady"
            @click="onMapClick"
            @moveend="onMoveEnd"
            @zoomend="onZoomEnd"
          >
            <l-tile-layer
              v-if="lightPollutionLayerEnabled"
              :url="lightPollutionTileUrl"
              attribution='VIIRS Nighttime Lights: <a href="https://eogdata.mines.edu/products/vnl/">EOG, Colorado School of Mines</a>'
              :no-wrap="true"
              :bounds="rasterBounds"
              :max-zoom="12"
              :min-zoom="4"
              :opacity="bortleOpacity"
              :keep-buffer="6"
              :update-when-idle="true"
              :update-when-zooming="false"
              :update-interval="250"
              pane="overlayPane"
              @loading="onLightPollutionTilesLoading"
              @load="onLightPollutionTilesLoaded"
            />

            <l-rectangle
              :bounds="rasterBounds"
              :weight="2"
              color="#00bcd4"
              :fill="false"
              :dash-array="'8 6'"
            />
            
            <l-marker
              v-for="session in sessionsWithCoordinates"
              v-if="showMarkersOnMap"
              :key="session.id"
              :lat-lng="[session.latitude, session.longitude]"
              :icon="getMarkerIcon(session.bortle || 5)"
              @click="onMarkerClick(session)"
            >
              <l-popup>
                <div>
                  <strong>{{ session.title }}</strong><br />
                  <span>{{ formatDate(session.start_time) }}</span>
                  <div v-if="session.object_name">{{ session.object_name }}</div>
                  <div v-if="session.bortle" class="mt-1">
                    <strong>Bortle:</strong> {{ session.bortle }}
                  </div>
                  <div class="session-popup-actions">
                    <v-btn
                      color="primary"
                      size="small"
                      variant="tonal"
                      @click.stop="goToSession(session.id)"
                    >
                      {{ $t('common.goTo') }}
                    </v-btn>
                  </div>
                </div>
              </l-popup>
            </l-marker>
          </l-map>

          <button
            v-if="showLightMapLoadingControl"
            type="button"
            class="light-map-loading-control"
            aria-hidden="true"
            tabindex="-1"
            disabled
          >
            <v-icon icon="mdi-loading" size="30" />
          </button>

          <div class="map-controls">
            <v-card elevation="4" class="pa-3 bortle-layer-card">
              <Switch
                v-model="lightPollutionLayerVisible"
                color="primary"
                hide-details
                density="compact"
                :disabled="!lightPollutionStatusLoaded || !lightPollutionMapAvailable"
                :label="$t('lightMap.bortleLayer')"
              />
              <div v-if="lightPollutionStatusLoaded && !lightPollutionMapAvailable" class="bortle-layer-warning">
                {{ $t('lightMap.uploadLightPollutionMapInSettings') }}
              </div>
            </v-card>
          </div>
        </div>
      </v-col>
    </v-row>

    <v-dialog v-model="showLightPollutionDialog" max-width="400px" persistent>
      <v-card>
        <v-card-title>Световое загрязнение</v-card-title>
        <v-card-text>
          <div><strong>Координаты:</strong> {{ clickedLat.toFixed(4) }}, {{ clickedLon.toFixed(4) }}</div>
          <div v-if="loadingPollution">
            <v-progress-circular indeterminate size="24" class="mr-2"></v-progress-circular>
            Загрузка данных...
          </div>
          <div v-else>
            <div><strong>Уровень Bortle:</strong> {{ formatBortle(lightPollutionData.bortle) }}</div>
            <div><strong>Значение:</strong> {{ lightPollutionData.value?.toFixed(2) || '—' }}</div>
            <div class="mt-2 text-caption">Источник: EOG, Colorado School of Mines (VIIRS Nighttime Lights)</div>
          </div>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="primary" @click="useCoordinates" :disabled="loadingPollution">Использовать координаты</v-btn>
          <v-btn @click="closeDialog">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onBeforeUnmount, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useSessionStore } from '../stores/sessionStore'
import { useThemeStore } from '../stores/themeStore'
import { useSettingsStore } from '../stores/settingsStore'
import { LMap, LTileLayer, LMarker, LPopup, LRectangle } from '@vue-leaflet/vue-leaflet'
import 'leaflet/dist/leaflet.css'
import 'maplibre-gl/dist/maplibre-gl.css'
import { setWorkerUrl } from 'maplibre-gl'
import { maplibreGL } from '@maplibre/maplibre-gl-leaflet'
import axios from 'axios'
import L from 'leaflet'
import { useRouter } from 'vue-router'
import Switch from '../components/elements/Switch.vue'

import { useI18n } from 'vue-i18n'

if (import.meta.env.PROD) {
  setWorkerUrl('/assets/maplibre-gl-worker.mjs')
}

const { t } = useI18n()
const router = useRouter()
const sessionStore = useSessionStore()
const themeStore = useThemeStore()
const { activeTheme } = storeToRefs(themeStore)
const settingsStore = useSettingsStore()


// Инициализация из store (с проверкой)
const savedZoom = settingsStore.mapZoom
const savedCenter = settingsStore.mapCenter
const zoom = ref(typeof savedZoom === 'number' && !isNaN(savedZoom) ? savedZoom : 6)
const center = ref(
  Array.isArray(savedCenter) && savedCenter.length === 2 &&
  typeof savedCenter[0] === 'number' && typeof savedCenter[1] === 'number'
    ? savedCenter
    : [55.751244, 37.618423]
)

const bounds = ref(null)
const rasterBounds = ref([
  [-65.0021, -180.0021],
  [75.0021, 180.0021]
])
const map = ref(null)
const openFreeMapLayer = ref(null)
const leafletMapRef = ref(null)
let openFreeMapResizeObserver = null
let lightPollutionMapUnmounted = false
const openFreeMapLoading = ref(true)
const lightPollutionTilesLoading = ref(false)
const lightPollutionLayerVisible = ref(true)
const lightPollutionMapAvailable = ref(false)
const lightPollutionStatusLoaded = ref(false)
const lightPollutionTileVersion = ref('3')
const lightPollutionLayerEnabled = computed(() => {
  return lightPollutionMapAvailable.value && lightPollutionLayerVisible.value
})
const lightPollutionTileUrl = computed(() => {
  return `/api/v1/light-pollution/tiles/{z}/{x}/{y}.png?v=${encodeURIComponent(lightPollutionTileVersion.value)}`
})
const showLightMapLoadingControl = computed(() => {
  return openFreeMapLoading.value || lightPollutionTilesLoading.value
})

const showLightPollutionDialog = ref(false)
const clickedLat = ref(0)
const clickedLon = ref(0)
const lightPollutionData = ref({})
const loadingPollution = ref(false)

const showMarkersOnMap = computed(() => settingsStore.showMarkersOnMap)
const bortleOpacity = computed(() => {
  let opacity = settingsStore.lightMapOpacity
  if (opacity === undefined || opacity === null) opacity = 0.7
  return Math.max(opacity, 0.05)
})

const isDarkTheme = computed(() => {
  if (activeTheme.value !== undefined && activeTheme.value !== null) {
    return activeTheme.value === 'dark'
  }
  return document.documentElement.classList.contains('dark-theme')
})

const openFreeMapStyleUrl = computed(() => {
  return isDarkTheme.value
    ? 'https://tiles.openfreemap.org/styles/dark'
    : 'https://tiles.openfreemap.org/styles/positron'
})

const bortleColors = {
  1: '#00ff00',
  2: '#88ff00',
  3: '#ccff00',
  4: '#ffcc00',
  5: '#ff8800',
  6: '#ff4400',
  7: '#ff0000',
  8: '#cc0000',
  9: '#990000'
}

function getMarkerIcon(bortle) {
  const color = bortleColors[bortle] || '#ff8800'
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 36" width="24" height="36">
      <path fill="${color}" stroke="#ffffff" stroke-width="1" 
        d="M12 0C6.5 0 2 4.5 2 10c0 5 8 15 10 16 2-1 10-11 10-16 0-5.5-4.5-10-10-10z"/>
      <circle fill="#ffffff" cx="12" cy="10" r="3"/>
    </svg>
  `
  return L.divIcon({
    html: svg,
    iconSize: [24, 36],
    iconAnchor: [12, 36],
    popupAnchor: [0, -36],
    className: 'custom-marker'
  })
}

const sessionsWithCoordinates = computed(() => {
  return sessionStore.items.filter(session => 
    session.latitude !== null && 
    session.longitude !== null &&
    !isNaN(session.latitude) &&
    !isNaN(session.longitude)
  )
})

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString()
}

function onMarkerClick(session) {
  console.log('Marker clicked:', session.title)
}

function goToSession(sessionId) {
  router.push(`/sessions/${sessionId}`)
}

async function onMapClick(event) {
  const { lat, lng } = event.latlng
  clickedLat.value = lat
  clickedLon.value = lng
  
  loadingPollution.value = true
  lightPollutionData.value = {}
  showLightPollutionDialog.value = true
  
  try {
    const response = await axios.post('/api/v1/light-pollution/', {
      lat: lat,
      lon: lng
    })
    lightPollutionData.value = response.data
  } catch (error) {
    console.error('Error fetching light pollution data:', error)
    lightPollutionData.value = { bortle: 'Ошибка', value: null }
  } finally {
    loadingPollution.value = false
  }
}

function closeDialog() {
  showLightPollutionDialog.value = false
  loadingPollution.value = false
}

async function useCoordinates() {
  if (loadingPollution.value) return

  const coords = `${clickedLat.value.toFixed(4)}, ${clickedLon.value.toFixed(4)}`

  try {
    await navigator.clipboard.writeText(coords)

    showLightPollutionDialog.value = false

    alert(t('lightMap.coordsCopied', { coords }))
  } catch (err) {
    console.error('Error copying:', err)
    alert(t('lightMap.coordsCopyError'))
  }
}

function formatBortle(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  return Number(value).toFixed(1)
}

function onLightPollutionTilesLoading() {
  if (lightPollutionLayerEnabled.value) {
    lightPollutionTilesLoading.value = true
  }
}

function onLightPollutionTilesLoaded() {
  lightPollutionTilesLoading.value = false
}

function onMoveEnd() {
  if (map.value) {
    const leafletMap = map.value.leafletObject
    if (leafletMap) {
      const c = leafletMap.getCenter()
      const newCenter = [c.lat, c.lng]
      center.value = newCenter
      settingsStore.setMapCenter(newCenter)
    }
  }
}

function onZoomEnd() {
  if (map.value) {
    const leafletMap = map.value.leafletObject
    if (leafletMap) {
      const newZoom = leafletMap.getZoom()
      zoom.value = newZoom
      settingsStore.setMapZoom(newZoom)
    }
  }
}

function isLeafletMapReady(leafletMap) {
  const container = leafletMap?.getContainer?.()
  return Boolean(
    !lightPollutionMapUnmounted &&
    leafletMap &&
    leafletMap._loaded &&
    leafletMap._mapPane &&
    container &&
    container.isConnected
  )
}

function resizeOpenFreeMap(leafletMap, maplibreMap = openFreeMapLayer.value?.getMaplibreMap?.()) {
  if (!isLeafletMapReady(leafletMap)) return

  leafletMap.invalidateSize()
  maplibreMap?.resize()
}

function createOpenFreeMapLayer(leafletMap) {
  if (!isLeafletMapReady(leafletMap)) return

  openFreeMapLoading.value = true
  openFreeMapLayer.value = maplibreGL({
    style: openFreeMapStyleUrl.value,
    interactive: false,
    attributionControl: false,
    pane: 'openfreemapPane',
    className: 'openfreemap-layer'
  }).addTo(leafletMap)

  const maplibreMap = openFreeMapLayer.value.getMaplibreMap()
  maplibreMap.once('load', () => {
    openFreeMapLoading.value = false
    resizeOpenFreeMap(leafletMap, maplibreMap)
  })
  maplibreMap.once('error', () => {
    openFreeMapLoading.value = false
  })

  requestAnimationFrame(() => {
    resizeOpenFreeMap(leafletMap, maplibreMap)
  })
}

function syncOpenFreeMapStyle() {
  const leafletMap = leafletMapRef.value
  if (!isLeafletMapReady(leafletMap)) return

  if (openFreeMapLayer.value) {
    leafletMap.removeLayer(openFreeMapLayer.value)
    openFreeMapLayer.value = null
  }

  openFreeMapLoading.value = true
  createOpenFreeMapLayer(leafletMap)
}

async function onMapReady(leafletMap) {
  lightPollutionMapUnmounted = false
  leafletMapRef.value = leafletMap

  leafletMap.attributionControl?.setPrefix(
    '<a href="https://leafletjs.com" title="Leaflet map library">Leaflet</a>'
  )
  leafletMap.attributionControl?.addAttribution(
    '<a href="https://openfreemap.org/">OpenFreeMap</a> © <a href="https://openmaptiles.org/">OpenMapTiles</a> Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
  )

  await nextTick()
  resizeOpenFreeMap(leafletMap)

  const basemapPane = leafletMap.createPane('openfreemapPane')
  basemapPane.style.zIndex = '200'
  basemapPane.style.pointerEvents = 'none'

  createOpenFreeMapLayer(leafletMap)

  openFreeMapResizeObserver?.disconnect()
  openFreeMapResizeObserver = new ResizeObserver(() => {
    resizeOpenFreeMap(leafletMap)
  })
  openFreeMapResizeObserver.observe(leafletMap.getContainer())
}

watch(openFreeMapStyleUrl, syncOpenFreeMapStyle)

watch(lightPollutionLayerEnabled, (enabled) => {
  if (!enabled) {
    lightPollutionTilesLoading.value = false
  }
})

async function fetchLightPollutionMapStatus() {
  try {
    const response = await axios.get('/api/v1/light-pollution/status')
    lightPollutionMapAvailable.value = Boolean(response.data?.exists)
    lightPollutionTileVersion.value = response.data?.updated_at
      ? `3-${response.data.updated_at}`
      : '3'
  } catch (error) {
    console.error('Error checking light pollution map:', error)
    lightPollutionMapAvailable.value = false
  } finally {
    lightPollutionStatusLoaded.value = true
  }
}

onMounted(() => {
  lightPollutionMapUnmounted = false
  void sessionStore.fetchSessions()
  void fetchLightPollutionMapStatus()
})

onBeforeUnmount(() => {
  lightPollutionMapUnmounted = true
  openFreeMapResizeObserver?.disconnect()
  openFreeMapResizeObserver = null

  const leafletMap = leafletMapRef.value
  if (isLeafletMapReady(leafletMap) && openFreeMapLayer.value) {
    leafletMap.removeLayer(openFreeMapLayer.value)
  }

  openFreeMapLayer.value = null
  leafletMapRef.value = null
})
</script>

<style scoped>
#map-container {
  background: #f0f0f0;
  position: relative;
}
.custom-marker {
  background: transparent;
  border: none;
}
.session-popup-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 8px;
}
.map-controls {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 1000;
}
.bortle-layer-card {
  border-radius: 8px;
}
.bortle-layer-warning {
  max-width: 260px;
  margin-top: 8px;
  color: rgba(var(--v-theme-on-surface), 0.72);
  font-size: 0.82rem;
  line-height: 1.35;
}
</style>
