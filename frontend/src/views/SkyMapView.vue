<template>
  <v-container fluid class="pa-0 sky-map-page">
    <v-row no-gutters class="sky-map-row">
      <v-col cols="12" class="sky-map-column">
        <div
          class="sky-map-box"
          :class="`sky-map-box--${skyMapTheme}`"
        >
          <div id="celestial-map" ref="mapEl" class="sky-map-canvas" />

          <div
            v-if="settingsStore.skyMapShowCapturedTargets"
            class="sky-map-captured-layer"
            aria-hidden="false"
          >
            <button
              v-for="target in capturedTargets"
              :key="target.key"
              type="button"
              class="sky-map-captured-pin"
              :class="`sky-map-captured-pin--${skyMapTheme}`"
              :style="capturedTargetStyle(target)"
              :title="capturedTargetTitle(target)"
              @pointerdown="beginObjectImagePress"
              @pointermove="updateObjectImagePress"
              @pointercancel="cancelObjectImagePress"
              @click.stop="selectCapturedTarget(target, $event)"
            >
              <v-icon :icon="capturedTargetIcon(target)" size="28" />
              <span v-if="target.sessions.length > 1" class="sky-map-captured-count">
                {{ target.sessions.length }}
              </span>
            </button>
          </div>

          <button
            type="button"
            class="sky-map-zoom-preset"
            title="Масштаб x3"
            aria-label="Установить масштаб карты x3"
            @click="setZoomLevel3"
          >
            x3
          </button>

          <div
            class="sky-map-zoom-slider-panel"
            :class="`sky-map-zoom-slider-panel--${skyMapTheme}`"
            @mousedown.stop
            @touchstart.stop
            @click.stop
            @wheel.stop
          >
            <span class="sky-map-zoom-slider-bound">x{{ SKY_MAP_ZOOM_MIN }}</span>
            <Slider
              v-model="skyMapZoomSlider"
              class="sky-map-zoom-slider"
              :min="SKY_MAP_ZOOM_SLIDER_MIN"
              :max="SKY_MAP_ZOOM_SLIDER_MAX"
              :step="1"
              hide-details
              density="compact"
            />
            <span class="sky-map-zoom-slider-value">{{ skyMapZoomDisplay }}</span>
            <span class="sky-map-zoom-slider-bound">x{{ SKY_MAP_ZOOM_MAX }}</span>
          </div>

          <button
            type="button"
            class="sky-map-catalog-indicator"
            :class="`sky-map-catalog-indicator--${skyMapTheme}`"
            aria-hidden="true"
            tabindex="-1"
            disabled
          >
            {{ activeStarCatalogLabel }}
          </button>

          <div
            v-if="selectedTarget"
            class="sky-map-target-marker"
            :style="selectedTargetStyle"
            aria-hidden="true"
          >
            <span class="sky-map-target-crosshair" />
            <span class="sky-map-target-label">{{ selectedTarget.label }}</span>
          </div>

          <v-sheet
            class="sky-map-search-panel"
            :class="`sky-map-search-panel--${skyMapTheme}`"
            elevation="0"
          >
            <v-text-field
              v-model="searchQuery"
              :placeholder="t('skyMap.searchPlaceholder')"
              clearable
              density="comfortable"
              variant="outlined"
              hide-details
              prepend-inner-icon="mdi-magnify"
              class="sky-map-search"
              @focus="searchResultsOpen = true"
            />

            <div
              v-if="searchQuery.trim() && searchResultsOpen"
              class="sky-map-search-results"
              :class="`sky-map-search-results--${skyMapTheme}`"
            >
              <div v-if="searchLoading" class="sky-map-search-state">
                <v-progress-circular indeterminate size="28" width="2" />
              </div>
              <div v-else-if="searchResults.length === 0" class="sky-map-search-state">
                {{ t('skyMap.noSearchResults') }}
              </div>
              <template v-else>
                <button
                  v-for="result in searchResults"
                  :key="result.key"
                  type="button"
                  class="sky-map-search-result"
                  @click="selectSearchResult(result)"
                >
                  <span class="sky-map-search-result-title">{{ searchResultTitle(result) }}</span>
                  <span
                    v-if="searchResultDetails(result)"
                    class="sky-map-search-result-details"
                  >
                    {{ searchResultDetails(result) }}
                  </span>
                </button>
              </template>
            </div>
          </v-sheet>

          <v-sheet
            class="sky-map-info"
            :class="`sky-map-info--${skyMapTheme}`"
            elevation="0"
          >
            <div class="sky-map-coordinate-row text-body-2">
              <span>{{ clickCoordinates }}</span>
              <span class="sky-map-field-size">{{ fieldSize }}</span>
            </div>
            <div v-if="nearestObject" class="text-body-2 mt-1">{{ nearestObject }}</div>
          </v-sheet>
        </div>
      </v-col>
    </v-row>

    <v-dialog v-model="objectImageDialog" max-width="760">
      <v-card class="sky-map-image-card" :class="`sky-map-image-card--${skyMapTheme}`">
        <v-card-title class="sky-map-image-title">
          <span>{{ objectImageTitle }}</span>
          <v-btn
            icon="mdi-close"
            variant="text"
            size="small"
            :aria-label="t('skyMap.closeImage')"
            @click="objectImageDialog = false"
          />
        </v-card-title>
        <v-card-text class="sky-map-image-content">
          <div v-if="objectImageLoading" class="sky-map-image-state">
            <v-progress-circular indeterminate size="36" width="3" />
          </div>
          <div v-else-if="objectImageError" class="sky-map-image-state">
            {{ t('skyMap.imageUnavailable') }}
          </div>
          <img
            v-show="!objectImageLoading && !objectImageError"
            :src="objectImageUrl"
            :alt="objectImageTitle"
            class="sky-map-object-image"
            @load="objectImageLoading = false"
            @error="onObjectImageError"
          >
        </v-card-text>
        <v-card-subtitle class="sky-map-image-footer">
          <span class="sky-map-image-credit">{{ t(objectImageCreditKey) }}</span>
          <div
            v-if="objectImageItems.length > 1"
            class="sky-map-image-nav"
            :aria-label="t('session.photos')"
          >
            <v-btn
              icon="mdi-chevron-left"
              variant="text"
              size="small"
              :disabled="objectImageIndex <= 0"
              @click="showPreviousObjectImage"
            />
            <span class="sky-map-image-nav-count">
              {{ objectImageIndex + 1 }} / {{ objectImageItems.length }}
            </span>
            <v-btn
              icon="mdi-chevron-right"
              variant="text"
              size="small"
              :disabled="objectImageIndex >= objectImageItems.length - 1"
              @click="showNextObjectImage"
            />
          </div>
        </v-card-subtitle>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import axios from 'axios'
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useSettingsStore } from '../stores/settingsStore'
import { useSessionStore } from '../stores/sessionStore'
import { useThemeStore } from '../stores/themeStore'
import Slider from '../components/elements/Slider.vue'

const { t, locale } = useI18n()
const settingsStore = useSettingsStore()
const sessionStore = useSessionStore()
const themeStore = useThemeStore()
const skyMapTheme = computed(() => themeStore.activeTheme)
const STAR_CATALOG_LEVELS = [6, 8, 14]
const SKY_MAP_ZOOM_MIN = 1
const SKY_MAP_ZOOM_MAX = 125
const SKY_MAP_ZOOM_SLIDER_MIN = 0
const SKY_MAP_ZOOM_SLIDER_MAX = 100
const mapEl = ref(null)
const clickCoordinates = ref(t('skyMap.emptyCoordinates'))
const fieldSize = ref('— × —')
const nearestObject = ref('')
const searchQuery = ref('')
const searchResults = ref([])
const searchLoading = ref(false)
const searchResultsOpen = ref(false)
const selectedTarget = ref(null)
const selectedTargetStyle = ref({ display: 'none' })
const objectImageDialog = ref(false)
const objectImageUrl = ref('')
const objectImageTitle = ref('')
const objectImageLoading = ref(false)
const objectImageError = ref(false)
const objectImageCreditKey = ref('skyMap.imageCreditTess')
const objectImageFallbackUrl = ref('')
const objectImageFallbackCreditKey = ref('')
const objectImageItems = ref([])
const objectImageIndex = ref(0)
const capturedTargetPositions = ref({})
const capturedTargetCatalogObjects = ref({})
const effectiveSkyMapStarLimit = ref(skyMapStarLimitForZoom(settingsStore.skyMapZoom, settingsStore.skyMapStarLimit))
const skyMapZoomSlider = ref(zoomToSliderValue(settingsStore.skyMapZoom))
const skyMapZoomDisplay = computed(() => formatSkyMapZoom(sliderValueToZoom(skyMapZoomSlider.value)))
const activeStarCatalogLabel = computed(() => `+${effectiveSkyMapStarLimit.value}m`)

let celestialReady = false
let planetTimer = null
let indexedStarData = null
let starSpatialIndex = new Map()
let starById = new Map()
let resizeObserver = null
let saveMapStateTimer = null
let searchTimer = null
let searchRequestId = 0
let capturedResolveRequestId = 0
let overlayTrackingFrame = null
let overlayTrackingTimer = null
let overlayTrackingActive = false
let skyMapTransitionCover = null
let skyMapTransitionTimer = null
let objectImagePressStartedAt = 0
let objectImagePressStartPoint = null
let objectImagePressMoved = false
let canvasDragStartPoint = null
let canvasDragActive = false
let syncingSkyMapZoomSlider = false

const STAR_INDEX_CELL_SIZE = 5
const OBJECT_IMAGE_PRESS_MOVE_TOLERANCE = 8
const SYSTEM_CATALOG_CODES = new Set(['M', 'NGC', 'IC'])
const DEFAULT_USER_CATALOG_COLOR = '#38bdf8'
const DSO_SYMBOLS = {
  gg: { shape: 'circle', fill: '#ff0000' },
  g: { shape: 'ellipse', fill: '#ff0000' },
  s: { shape: 'ellipse', fill: '#ff0000' },
  s0: { shape: 'ellipse', fill: '#ff0000' },
  sd: { shape: 'ellipse', fill: '#ff0000' },
  e: { shape: 'ellipse', fill: '#ff0000' },
  i: { shape: 'ellipse', fill: '#ff0000' },
  oc: { shape: 'circle', fill: '#ff9900', stroke: '#ff9900', width: 2 },
  gc: { shape: 'circle', fill: '#ff9900' },
  en: { shape: 'square', fill: '#ff00cc' },
  bn: { shape: 'square', fill: '#ff00cc' },
  sfr: { shape: 'square', fill: '#cc00ff' },
  rn: { shape: 'square', fill: '#0000ff' },
  pn: { shape: 'diamond', fill: '#00cccc' },
  snr: { shape: 'diamond', fill: '#ff00cc' },
  dn: { shape: 'square', fill: '#999999', stroke: '#999999', width: 2 },
  pos: { shape: 'marker', fill: '#cccccc', stroke: '#cccccc', width: 1.5 },
  nova: { shape: 'sparkle', fill: '#36c9ff' },
  sn: { shape: 'sparkle-ring', fill: '#36c9ff', stroke: '#36c9ff', width: 1.5 }
}

const celestialLanguages = new Set([
  'ar', 'cz', 'de', 'ee', 'el', 'en', 'es', 'fa', 'fi', 'fr',
  'he', 'hi', 'it', 'ja', 'ko', 'la', 'ru', 'tr', 'zh'
])

const allCapturedTargets = computed(() => {
  const targets = new Map()
  for (const session of sessionStore.items) {
    const coordinates = sessionCapturedCoordinates(session)
    if (!coordinates) continue

    const catalogObjectId = session.catalog_object_id || session.catalog_object?.id
    const label = capturedSessionLabel(session)
    const magnitude = sessionCapturedMagnitude(session)
    const searchQuery = capturedSessionSearchQuery(session)
    const normalizedCatalogObjectId = normalizeCatalogObjectId(catalogObjectId)
    const key = catalogObjectId
      ? `catalog:${catalogObjectId}`
      : `custom:${label.toUpperCase()}:${coordinates[0].toFixed(4)}:${coordinates[1].toFixed(4)}`
    const existing = targets.get(key)
    if (existing) {
      existing.sessions.push(session)
      if (Number.isFinite(magnitude)) existing.magnitudes.push(magnitude)
      if (searchQuery) existing.searchQueries.add(searchQuery)
      if (normalizedCatalogObjectId) existing.catalogObjectIds.add(normalizedCatalogObjectId)
      if (new Date(session.start_time || 0) > new Date(existing.latestSession.start_time || 0)) {
        existing.latestSession = session
      }
    } else {
      targets.set(key, {
        key,
        label,
        coordinates,
        catalogObjectIds: new Set(normalizedCatalogObjectId ? [normalizedCatalogObjectId] : []),
        magnitudes: Number.isFinite(magnitude) ? [magnitude] : [],
        searchQueries: new Set(searchQuery ? [searchQuery] : []),
        sessions: [session],
        latestSession: session
      })
    }
  }

  return [...targets.values()].sort((a, b) => a.label.localeCompare(b.label))
})

const capturedTargets = computed(() => {
  return settingsStore.skyMapShowCapturedTargets ? allCapturedTargets.value : []
})

function celestialLanguage() {
  const language = String(locale.value || 'en').toLowerCase().split('-')[0]
  return celestialLanguages.has(language) ? language : 'en'
}

function normalizeCatalogCode(value) {
  return String(value || '').trim().toUpperCase()
}

function skyMapCatalogQuery() {
  return settingsStore.skyMapVisibleCatalogs
    .map(code => normalizeCatalogCode(code))
    .filter(Boolean)
    .join(',')
}

function customCatalogStyle(feature) {
  const code = normalizeCatalogCode(feature?.properties?.catalog)
  if (!code || SYSTEM_CATALOG_CODES.has(code)) return null
  const color = settingsStore.skyMapCatalogColors?.[code] || DEFAULT_USER_CATALOG_COLOR
  if (!/^#[0-9a-f]{6}$/i.test(color)) return null
  return {
    fill: color,
    stroke: color,
    width: 1.7
  }
}

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector(`script[data-sky-src="${src}"]`)
    if (existing) {
      if (existing.dataset.loaded === 'true') resolve()
      else {
        existing.addEventListener('load', resolve, { once: true })
        existing.addEventListener('error', reject, { once: true })
      }
      return
    }

    const script = document.createElement('script')
    script.async = false
    script.dataset.skySrc = src
    script.addEventListener('load', () => {
      script.dataset.loaded = 'true'
      resolve()
    }, { once: true })
    script.addEventListener('error', () => reject(new Error(`Failed to load ${src}`)), { once: true })

    if (src.endsWith('/celestial.min.js')) {
      fetch(src)
        .then((response) => {
          if (!response.ok) throw new Error(`Failed to load ${src}: ${response.status}`)
          return response.text()
        })
        .then((source) => {
          const starFill = 'ee.closePath(),ee.fill(),$.stars.designation'
          const starFillWithOutline = 'ee.closePath(),ee.fill(),$.stars.style.stroke&&ee.stroke(),$.stars.designation'
          const starDataLoad = 'var a=o(e,$.transform);qt.selectAll(J+" .stars")'
          const exposedStarDataLoad = 'var a=o(e,$.transform);tt.starData=a.features;tt.onCatalogData&&tt.onCatalogData();qt.selectAll(J+" .stars")'
          const dsoDataLoad = 'var a=o(e,$.transform);qt.selectAll(J+" .dsos")'
          const exposedDsoDataLoad = 'var a=o(e,$.transform);tt.customDsoStyle&&a.features.forEach(function(t){var e=tt.customDsoStyle(t);e&&(t.properties.customStyle=e)});tt.dsoData=a.features;tt.onCatalogData&&tt.onCatalogData();qt.selectAll(J+" .dsos")'
          const starNamesLoad = 'Object.assign(lt,e),y()'
          const exposedStarNamesLoad = 'Object.assign(lt,e),tt.starNames=lt,tt.onCatalogData&&tt.onCatalogData(),y()'
          const dsoNamesLoad = 'Object.assign(ct,e),y()'
          const exposedDsoNamesLoad = 'Object.assign(ct,e),tt.dsoNames=ct,tt.onCatalogData&&tt.onCatalogData(),y()'
          const starDesignationLabel = 'ee.fillText(W(t.id),e[0]+a,e[1])'
          const spacedStarDesignationLabel = 'ee.fillText(W(t.id),e[0]+a+8,e[1])'
          const starProperNameLabel = 'ee.fillText(R(t.id),e[0]-a,e[1])'
          const spacedStarProperNameLabel = 'ee.fillText(R(t.id),e[0]-a-8,e[1])'
          const dsoLabel = 'ee.fillText(G(t),e[0]+n,e[1]-n)'
          const spacedDsoLabel = 'ee.fillText(G(t),e[0]+n+8,e[1]-n)'
          const dsoStyle = 'T(!0===$.dsos.colors?$.dsos.symbols[a]:$.dsos.style);var n=N(t,e);k($.dsos.symbols[a],"stroke")?ee.stroke():ee.fill(),$.dsos.names&&E(t.properties,$.dsos.nameLimit*Kt)&&(j($.dsos.nameStyle),!0===$.dsos.colors&&(ee.fillStyle=$.dsos.symbols[a].fill),ee.fillText(G(t),e[0]+n,e[1]-n))'
          const customDsoStyle = 'var r=t.properties.customStyle||null,s=!0===$.dsos.colors?Object.assign({},$.dsos.symbols[a]||$.dsos.style,r||{}):Object.assign({},$.dsos.style,r||{});T(s);var n=N(t,e);k(s,"stroke")?ee.stroke():ee.fill(),$.dsos.names&&E(t.properties,$.dsos.nameLimit*Kt)&&(j($.dsos.nameStyle),s.fill&&(ee.fillStyle=s.fill),ee.fillText(G(t),e[0]+n+8,e[1]-n))'
          const planetLabel = 'ee.fillText(d,l[0]-s/2,l[1]+s/2)'
          const spacedPlanetLabel = 'ee.fillText(d,l[0]-s/2-8,l[1]+s/2)'
          const canvasMarkerShape = 'marker:function(t){var a=Math.sqrt(n()),r=a/2;return t.moveTo(e[0],e[1]-r),t.lineTo(e[0],e[1]+r),t.moveTo(e[0]-r,e[1]),t.lineTo(e[0]+r,e[1]),t.closePath(),r},"cross-circle"'
          const canvasMarkerWithSparkles = 'marker:function(t){var a=Math.sqrt(n()),r=a/2;return t.moveTo(e[0],e[1]-r),t.lineTo(e[0],e[1]+r),t.moveTo(e[0]-r,e[1]),t.lineTo(e[0]+r,e[1]),t.closePath(),r},sparkle:function(t){var a=Math.sqrt(n()),r=a/1.5,s=Math.max(1.25,a/6);return t.moveTo(e[0],e[1]-r),t.lineTo(e[0]+s,e[1]-s),t.lineTo(e[0]+r,e[1]),t.lineTo(e[0]+s,e[1]+s),t.lineTo(e[0],e[1]+r),t.lineTo(e[0]-s,e[1]+s),t.lineTo(e[0]-r,e[1]),t.lineTo(e[0]-s,e[1]-s),t.closePath(),r},"sparkle-ring":function(t){var a=Math.sqrt(n()),r=a/1.5,s=Math.max(1.25,a/6),o=1.3*r;return t.moveTo(e[0],e[1]-r),t.lineTo(e[0]+s,e[1]-s),t.lineTo(e[0]+r,e[1]),t.lineTo(e[0]+s,e[1]+s),t.lineTo(e[0],e[1]+r),t.lineTo(e[0]-s,e[1]+s),t.lineTo(e[0]-r,e[1]),t.lineTo(e[0]-s,e[1]-s),t.closePath(),t.fill(),t.beginPath(),t.arc(e[0],e[1],o,0,2*Math.PI),t.closePath(),o},"cross-circle"'
          const patchedSource = source
            .replace(starFill, starFillWithOutline)
            .replace(starDataLoad, exposedStarDataLoad)
            .replace(dsoDataLoad, exposedDsoDataLoad)
            .replace(starNamesLoad, exposedStarNamesLoad)
            .replace(dsoNamesLoad, exposedDsoNamesLoad)
            .replace(starDesignationLabel, spacedStarDesignationLabel)
            .replace(starProperNameLabel, spacedStarProperNameLabel)
            .replace(dsoStyle, customDsoStyle)
            .replace(dsoLabel, spacedDsoLabel)
            .replace(planetLabel, spacedPlanetLabel)
            .replace(canvasMarkerShape, canvasMarkerWithSparkles)
          if (!patchedSource.includes(starFillWithOutline)) {
            throw new Error('Failed to enable the light-map star outline')
          }
          if (!patchedSource.includes(exposedStarDataLoad)) {
            throw new Error('Failed to expose the Celestial star catalog')
          }
          if (!patchedSource.includes(exposedDsoDataLoad)) {
            throw new Error('Failed to expose the Celestial DSO catalog')
          }
          if (!patchedSource.includes(exposedStarNamesLoad)) {
            throw new Error('Failed to expose the Celestial star names')
          }
          if (!patchedSource.includes(exposedDsoNamesLoad)) {
            throw new Error('Failed to expose the Celestial DSO names')
          }
          if (!patchedSource.includes(spacedStarDesignationLabel) ||
              !patchedSource.includes(spacedStarProperNameLabel) ||
              !patchedSource.includes(spacedDsoLabel) ||
              !patchedSource.includes(spacedPlanetLabel)) {
            throw new Error('Failed to space the Celestial object labels')
          }
          if (!patchedSource.includes(canvasMarkerWithSparkles)) {
            throw new Error('Failed to install the Celestial nova markers')
          }
          if (!patchedSource.includes(customDsoStyle)) {
            throw new Error('Failed to install the Celestial user catalog colors')
          }
          script.textContent = patchedSource
          document.body.appendChild(script)
          script.dataset.loaded = 'true'
          resolve()
        })
        .catch(reject)
      return
    }

    script.src = src
    document.body.appendChild(script)
  })
}

function ensureCss(href) {
  if (document.querySelector(`link[data-sky-css="${href}"]`)) return
  const link = document.createElement('link')
  link.rel = 'stylesheet'
  link.href = href
  link.dataset.skyCss = href
  document.head.appendChild(link)
}

function themeConfig() {
  const dark = skyMapTheme.value === 'dark'
  return {
    background: {
      fill: dark ? '#02050d' : '#edf1f7',
      opacity: 1,
      stroke: dark ? '#0a0f1a' : '#d0d7e2',
      width: 1.5
    },
    stars: {
      style: dark
        ? { fill: '#ffffff', opacity: 1 }
        : { fill: '#1f2a44', stroke: 'rgba(31, 42, 68, 0.68)', width: 1, opacity: 0.95 },
      designationStyle: {
        fill: dark ? '#cfd6e6' : '#2b3f66',
        font: '10px Helvetica, Arial, sans-serif',
        align: 'left',
        baseline: 'top'
      }
    },
    dsos: {
      style: {
        fill: dark ? '#d6dbe6' : '#2d3f61',
        stroke: dark ? '#d6dbe6' : '#2d3f61',
        width: 1.2,
        opacity: 0.9
      },
      nameStyle: {
        fill: dark ? '#cfd6e6' : '#2d3f61',
        font: '10px Helvetica, Arial, sans-serif',
        align: 'left',
        baseline: 'top'
      }
    },
    lines: {
      graticule: {
        show: settingsStore.skyMapShowGrid,
        stroke: dark ? '#51607a' : '#94a2bb',
        width: 0.7,
        opacity: 0.6,
        lon: { pos: [''], fill: dark ? '#aab4c7' : '#50617f', font: '10px Helvetica, Arial, sans-serif' },
        lat: { pos: [''], fill: dark ? '#aab4c7' : '#50617f', font: '10px Helvetica, Arial, sans-serif' }
      },
      equatorial: {
        show: settingsStore.skyMapShowGrid,
        stroke: dark ? '#7586a6' : '#7f90b0',
        width: 1,
        opacity: 0.6
      }
    },
    constellations: {
      lines: settingsStore.skyMapShowConstellations,
      names: settingsStore.skyMapShowConstellations,
      bounds: settingsStore.skyMapShowConstellationBounds
    },
    mw: {
      show: settingsStore.skyMapShowDSO,
      style: { fill: dark ? '#f5f8ff' : '#5e6f90', opacity: dark ? 0.12 : 0.08 }
    }
  }
}

function normalizedSkyMapStarLimit(value) {
  const limit = Number(value)
  return STAR_CATALOG_LEVELS.includes(limit) ? limit : 6
}

function clampSkyMapStarLimit(value, maxLimit = settingsStore.skyMapStarLimit) {
  const normalizedMax = normalizedSkyMapStarLimit(maxLimit)
  const normalizedValue = normalizedSkyMapStarLimit(value)
  return STAR_CATALOG_LEVELS
    .filter(limit => limit <= normalizedMax)
    .reduce((best, limit) => normalizedValue >= limit ? limit : best, 6)
}

function skyMapStarLimitForZoom(zoom, maxLimit, currentLimit = null) {
  const normalizedMax = normalizedSkyMapStarLimit(maxLimit)
  const current = currentLimit === null
    ? null
    : clampSkyMapStarLimit(currentLimit, normalizedMax)
  const zoomValue = Number.isFinite(Number(zoom)) ? Number(zoom) : 1

  if (current === null) {
    if (zoomValue > 5) return clampSkyMapStarLimit(14, normalizedMax)
    if (zoomValue > 2) return clampSkyMapStarLimit(8, normalizedMax)
    return 6
  }

  if (current >= 14) {
    return clampSkyMapStarLimit(zoomValue <= 4.65 ? 8 : 14, normalizedMax)
  }
  if (current >= 8) {
    if (zoomValue <= 1.85) return 6
    if (zoomValue >= 5.35) return clampSkyMapStarLimit(14, normalizedMax)
    return clampSkyMapStarLimit(8, normalizedMax)
  }
  return clampSkyMapStarLimit(zoomValue >= 2.25 ? 8 : 6, normalizedMax)
}

function currentSkyMapZoom() {
  const zoom = window.Celestial?.zoomBy?.()
  if (Number.isFinite(zoom)) return zoom
  return Number.isFinite(settingsStore.skyMapZoom) ? settingsStore.skyMapZoom : 1
}

function clampedSkyMapZoom(value) {
  const zoom = Number(value)
  if (!Number.isFinite(zoom)) return SKY_MAP_ZOOM_MIN
  return Math.min(SKY_MAP_ZOOM_MAX, Math.max(SKY_MAP_ZOOM_MIN, zoom))
}

function zoomToSliderValue(zoom) {
  const clampedZoom = clampedSkyMapZoom(zoom)
  const ratio = Math.log(clampedZoom / SKY_MAP_ZOOM_MIN) / Math.log(SKY_MAP_ZOOM_MAX / SKY_MAP_ZOOM_MIN)
  return Math.round((SKY_MAP_ZOOM_SLIDER_MIN + ratio * (SKY_MAP_ZOOM_SLIDER_MAX - SKY_MAP_ZOOM_SLIDER_MIN)) * 100) / 100
}

function sliderValueToZoom(value) {
  const sliderValue = Math.min(SKY_MAP_ZOOM_SLIDER_MAX, Math.max(SKY_MAP_ZOOM_SLIDER_MIN, Number(value) || 0))
  const ratio = (sliderValue - SKY_MAP_ZOOM_SLIDER_MIN) / (SKY_MAP_ZOOM_SLIDER_MAX - SKY_MAP_ZOOM_SLIDER_MIN)
  return SKY_MAP_ZOOM_MIN * Math.exp(Math.log(SKY_MAP_ZOOM_MAX / SKY_MAP_ZOOM_MIN) * ratio)
}

function formatSkyMapZoom(zoom) {
  const value = clampedSkyMapZoom(zoom)
  if (value >= 100) return `x${Math.round(value)}`
  if (value >= 10) return `x${value.toFixed(1)}`
  return `x${value.toFixed(2)}`
}

function syncSkyMapZoomSlider(zoom = currentSkyMapZoom()) {
  syncingSkyMapZoomSlider = true
  skyMapZoomSlider.value = zoomToSliderValue(zoom)
  requestAnimationFrame(() => {
    syncingSkyMapZoomSlider = false
  })
}

function applySkyMapZoom(zoom) {
  if (!celestialReady || !window.Celestial) return
  const currentZoom = window.Celestial.zoomBy()
  const nextZoom = clampedSkyMapZoom(zoom)
  if (!Number.isFinite(currentZoom) || currentZoom <= 0) return
  if (Math.abs(currentZoom - nextZoom) < 0.001) return

  window.Celestial.zoomBy(nextZoom / currentZoom)
  updateFieldSize()
  updateMapOverlays()
  scheduleMapStateSave()
}

function buildConfig() {
  const ui = themeConfig()
  const dark = skyMapTheme.value === 'dark'
  const maxStarLimit = normalizedSkyMapStarLimit(settingsStore.skyMapStarLimit)
  const starLimit = clampSkyMapStarLimit(effectiveSkyMapStarLimit.value, maxStarLimit)
  const dsoDataParams = new URLSearchParams({ max_magnitude: String(maxStarLimit) })
  if (Array.isArray(settingsStore.skyMapVisibleCatalogs)) {
    dsoDataParams.set('catalogs', skyMapCatalogQuery())
  }
  const starCatalog = starLimit === 14
    ? 'stars.14.json'
    : starLimit === 8
      ? 'stars.8.json'
      : 'stars.6.json'
  const savedCenter = Array.isArray(settingsStore.skyMapCenter)
    ? settingsStore.skyMapCenter
    : [0, 0, 0]
  const savedZoom = Number.isFinite(settingsStore.skyMapZoom)
    ? settingsStore.skyMapZoom
    : 2
  return {
    container: 'celestial-map',
    width: 0,
    interactive: true,
    controls: true,
    form: false,
    projection: 'aitoff',
    transform: 'equatorial',
    center: [...savedCenter],
    follow: 'center',
    zoomlevel: 1,
    zoomextend: SKY_MAP_ZOOM_MAX,
    disableAnimations: true,
    lang: celestialLanguage(),
    culture: 'iau',
    datapath: '/vendor/celestial/data/',
    stars: {
      show: true,
      limit: starLimit,
      colors: true,
      size: 6,
      exponent: -0.28,
      data: starCatalog,
      designation: settingsStore.skyMapShowStarLabels,
      designationType: 'desig',
      designationLimit: Math.min(starLimit, 6),
      propername: false,
      ...ui.stars
    },
    dsos: {
      show: settingsStore.skyMapShowDSO,
      limit: starLimit,
      colors: true,
      names: settingsStore.skyMapShowDSOLabels,
      namesType: 'desig',
      nameLimit: starLimit,
      data: `../../../api/v1/catalog/map?${dsoDataParams}`,
      exponent: 1.4,
      symbols: DSO_SYMBOLS,
      ...ui.dsos
    },
    planets: {
      show: settingsStore.skyMapShowPlanets,
      names: false,
      symbolType: 'symbol'
    },
    constellations: {
      namesType: 'iau',
      nameStyle: {
        fill: dark ? '#dde2ef' : '#2d3f61',
        align: 'center',
        baseline: 'middle',
        font: ['13px Helvetica, Arial, sans-serif']
      },
      lineStyle: { stroke: dark ? '#b7bfce' : '#6d7e9d', width: 0.9, opacity: 0.65 },
      boundStyle: { stroke: dark ? '#7795c9' : '#526f9f', width: 0.8, opacity: 0.72, dash: [4, 3] },
      ...ui.constellations
    },
    lines: ui.lines,
    mw: ui.mw,
    background: ui.background
  }
}

function selectedDate() {
  const date = settingsStore.skyMapDateTime
    ? new Date(settingsStore.skyMapDateTime)
    : new Date()
  return Number.isNaN(date.getTime()) ? new Date() : date
}

function toLocalDateTimeValue(date) {
  const pad = value => String(value).padStart(2, '0')
  return [
    date.getFullYear(),
    pad(date.getMonth() + 1),
    pad(date.getDate())
  ].join('-') + `T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function applyDateTime() {
  if (!window.Celestial) return
  window.Celestial.date(selectedDate())
  window.Celestial.redraw()
}

function normalizeLongitude(longitude) {
  return ((longitude + 180) % 360 + 360) % 360
}

function parseCoordinateParts(value) {
  const input = String(value || '').trim()
  if (!input) return null
  const sign = input.startsWith('-') ? -1 : 1
  const unsigned = input.replace(/^[+-]/, '')
  const parts = unsigned.match(/\d+(?:\.\d+)?/g)?.map(Number) || []
  if (!parts.length || parts.some(part => !Number.isFinite(part))) return null

  const primary = parts[0]
  const minutes = parts[1] || 0
  const seconds = parts[2] || 0
  if (minutes < 0 || minutes >= 60 || seconds < 0 || seconds >= 60) return null
  return sign * (primary + minutes / 60 + seconds / 3600)
}

function parseRaDegrees(value) {
  const hours = parseCoordinateParts(value)
  if (!Number.isFinite(hours) || hours < 0 || hours > 24) return null
  return (hours % 24) * 15
}

function parseDecDegrees(value) {
  const degrees = parseCoordinateParts(value)
  if (!Number.isFinite(degrees) || degrees < -90 || degrees > 90) return null
  return degrees
}

function validSkyCoordinates(raDegrees, decDegrees) {
  if (!Number.isFinite(raDegrees) || !Number.isFinite(decDegrees)) return null
  if (raDegrees < 0 || raDegrees >= 360 || decDegrees < -90 || decDegrees > 90) return null
  return [raDegrees, decDegrees]
}

function catalogObjectCoordinates(catalogObject) {
  if (!catalogObject) return null
  if (catalogObject.ra_decimal !== null && catalogObject.ra_decimal !== undefined &&
      catalogObject.dec_decimal !== null && catalogObject.dec_decimal !== undefined) {
    const raHours = Number(catalogObject.ra_decimal)
    const decDegrees = Number(catalogObject.dec_decimal)
    const decimalCoordinates = validSkyCoordinates(raHours * 15, decDegrees)
    if (decimalCoordinates) return decimalCoordinates
  }

  return validSkyCoordinates(
    parseRaDegrees(catalogObject.ra),
    parseDecDegrees(catalogObject.dec)
  )
}

function sessionCapturedCoordinates(session) {
  return catalogObjectCoordinates(session.catalog_object) ||
    validSkyCoordinates(parseRaDegrees(session.ra), parseDecDegrees(session.dec))
}

function capturedSessionLabel(session) {
  const catalogObject = session.catalog_object
  const catalogDesignation = [
    catalogObject?.catalog,
    catalogObject?.number
  ].filter(Boolean).join(' ')
  return String(
    session.object_name ||
    catalogObject?.common_name ||
    catalogObject?.name ||
    catalogDesignation ||
    session.title ||
    'Captured target'
  ).trim()
}

function sessionCapturedMagnitude(session) {
  const magnitude = Number(session.catalog_object?.magnitude)
  return Number.isFinite(magnitude) ? magnitude : null
}

function normalizeCatalogObjectId(value) {
  const id = Number(value)
  return Number.isFinite(id) ? String(id) : ''
}

function capturedSessionSearchQuery(session) {
  const catalogObject = session.catalog_object
  const values = [
    session.object_name,
    session.title,
    catalogObject?.name,
    catalogObject?.common_name,
    [catalogObject?.catalog, catalogObject?.number].filter(Boolean).join(' ')
  ]

  for (const value of values) {
    const normalized = String(value || '')
      .replace(/^М(?=\s*\d)/i, 'M')
      .replace(/\s+/g, ' ')
      .trim()
    const match = normalized.match(/\b(M|NGC|IC)\s*([0-9]+[A-Z]?)\b/i)
    if (match) return `${match[1].toUpperCase()} ${match[2].toUpperCase()}`
  }

  return ''
}

function objectSearchQueryFromValue(value) {
  const normalized = String(value || '')
    .replace(/^М(?=\s*\d)/i, 'M')
    .replace(/\s+/g, ' ')
    .trim()
  const match = normalized.match(/\b(M|NGC|IC)\s*([0-9]+[A-Z]?)\b/i)
  return match ? `${match[1].toUpperCase()} ${match[2].toUpperCase()}` : ''
}

function hitSearchQueries(hit) {
  const feature = hit?.feature
  const properties = feature?.properties || {}
  const values = [
    [properties.catalog, properties.catalog_number].filter(Boolean).join(' '),
    properties.desig,
    properties.name,
    properties.common_name,
    feature?.id
  ]
  return new Set(values.map(objectSearchQueryFromValue).filter(Boolean))
}

function catalogObjectSkyCoordinates(item) {
  const raHours = Number(item?.ra_decimal)
  const decDegrees = Number(item?.dec_decimal)
  return validSkyCoordinates(raHours * 15, decDegrees)
}

function coordinateDistanceDegrees(first, second) {
  const [firstRa, firstDec] = first
  const [secondRa, secondDec] = second
  const rawRaDelta = Math.abs(firstRa - secondRa)
  const raDelta = Math.min(rawRaDelta, 360 - rawRaDelta) *
    Math.cos(((firstDec + secondDec) / 2) * Math.PI / 180)
  return Math.hypot(raDelta, firstDec - secondDec)
}

function resolvedCapturedTargetObject(target) {
  return capturedTargetCatalogObjects.value[target.key] || null
}

function capturedTargetIsBelowLimit(target) {
  const resolvedObject = resolvedCapturedTargetObject(target)
  const magnitudes = [...target.magnitudes]
  const resolvedMagnitude = Number(resolvedObject?.magnitude)
  if (Number.isFinite(resolvedMagnitude)) magnitudes.push(resolvedMagnitude)
  return magnitudes.some(magnitude => magnitude > settingsStore.skyMapStarLimit)
}

function photoDisplayUrl(photo) {
  return String(photo?.original_url || photo?.preview_url || '').trim()
}

function sessionPhotosWithUrls(session) {
  const photos = (session?.photos || []).filter(photo => photoDisplayUrl(photo))
  const previewPhotos = photos.filter(photo => photo.use_as_map_preview)
  return previewPhotos.length ? previewPhotos : photos
}

function latestFirstSessions(sessions) {
  return [...sessions].sort((left, right) => {
    return new Date(right.start_time || 0) - new Date(left.start_time || 0)
  })
}

function capturedTargetPhoto(target) {
  const session = latestFirstSessions(target?.sessions || [])[0]
  const photo = sessionPhotosWithUrls(session)[0]
  if (photo) {
    return {
      photo,
      session,
      url: photoDisplayUrl(photo)
    }
  }
  return null
}

function capturedTargetPhotoItems(target, skyViewImage = null) {
  return latestFirstSessions(target?.sessions || [])
    .map((session) => {
      const photo = sessionPhotosWithUrls(session)[0]
      const url = photoDisplayUrl(photo)
      if (!url) return null
      return {
        title: capturedTargetSessionTitle(target, session),
        url,
        creditKey: 'skyMap.imageCreditLocalSession',
        fallbackUrl: skyViewImage?.url || '',
        fallbackCreditKey: skyViewImage?.creditKey || ''
      }
    })
    .filter(Boolean)
}

function capturedTargetSessionTitle(target, session) {
  const date = session?.start_time
    ? new Date(session.start_time).toLocaleDateString()
    : ''
  const sessionTitle = String(session?.title || '').trim()
  return [
    target?.label,
    sessionTitle && sessionTitle !== target?.label ? sessionTitle : '',
    date
  ].filter(Boolean).join(' | ')
}

function capturedTargetMatchesHit(target, hit) {
  if (hit?.type !== 'dso') return false
  const feature = hit?.feature
  if (!feature) return false

  const hitCatalogObjectId = normalizeCatalogObjectId(feature.properties?.catalog_id)
  if (hitCatalogObjectId && target.catalogObjectIds.has(hitCatalogObjectId)) return true

  const queries = hitSearchQueries(hit)
  if ([...queries].some(query => target.searchQueries.has(query))) return true

  const coordinates = feature.geometry?.coordinates
  return Array.isArray(coordinates) &&
    Number.isFinite(coordinates[0]) &&
    Number.isFinite(coordinates[1]) &&
    coordinateDistanceDegrees(target.coordinates, coordinates) <= 0.25
}

function capturedObjectPhoto(hit) {
  return capturedTargetPhoto(capturedObjectTarget(hit))
}

function capturedObjectTarget(hit) {
  if (hit?.type !== 'dso') return null
  return allCapturedTargets.value.find(target => capturedTargetMatchesHit(target, hit)) || null
}

function skyViewImageData(ra, dec) {
  const params = new URLSearchParams({
    ra: String(ra),
    dec: String(dec),
    size: '240',
    survey: settingsStore.skyMapImageSurvey
  })
  return {
    url: `/api/v1/catalog/image?${params}`,
    creditKey: settingsStore.skyMapImageSurvey === 'mellinger_red'
      ? 'skyMap.imageCreditMellingerRed'
      : 'skyMap.imageCreditTess'
  }
}

async function resolveCapturedTargetCatalogObject(target) {
  if (target.magnitudes.length > 0 || target.searchQueries.size === 0) return null

  for (const query of target.searchQueries) {
    try {
      const response = await axios.get('/api/v1/catalog/search', {
        params: { q: query, limit: 6 }
      })
      const candidates = Array.isArray(response.data) ? response.data : []
      const exact = candidates.find(item => {
        const designation = `${item.catalog || ''} ${item.number || ''}`
          .replace(/\s+/g, ' ')
          .trim()
          .toUpperCase()
        return designation === query.toUpperCase()
      })
      const close = candidates.find(item => {
        const coordinates = catalogObjectSkyCoordinates(item)
        return coordinates && coordinateDistanceDegrees(target.coordinates, coordinates) <= 0.25
      })
      const match = exact || close
      if (match) return match
    } catch (error) {
      console.error('[SkyMap] Failed to resolve captured target:', query, error)
    }
  }

  return null
}

async function resolveCapturedTargetCatalogObjects() {
  const requestId = ++capturedResolveRequestId
  const nextResolved = { ...capturedTargetCatalogObjects.value }

  await Promise.all(allCapturedTargets.value.map(async (target) => {
    if (nextResolved[target.key] || target.magnitudes.length > 0 || target.searchQueries.size === 0) return
    const resolved = await resolveCapturedTargetCatalogObject(target)
    if (requestId !== capturedResolveRequestId) return
    if (resolved) nextResolved[target.key] = resolved
  }))

  if (requestId !== capturedResolveRequestId) return
  capturedTargetCatalogObjects.value = nextResolved
  requestAnimationFrame(updateMapOverlays)
}

function capturedTargetIcon(target) {
  const multiple = target.sessions.length > 1
  if (skyMapTheme.value === 'dark') {
    return multiple ? 'mdi-map-marker-multiple' : 'mdi-map-marker-star'
  }
  return multiple ? 'mdi-map-marker-multiple-outline' : 'mdi-map-marker-star-outline'
}

function capturedTargetTitle(target) {
  const latestDate = target.latestSession?.start_time
    ? new Date(target.latestSession.start_time).toLocaleDateString()
    : ''
  return [
    target.label,
    t('skyMap.capturedSessions', { count: target.sessions.length }),
    latestDate
  ].filter(Boolean).join(' | ')
}

function capturedTargetStyle(target) {
  const position = capturedTargetPositions.value[target.key]
  if (!position) return { display: 'none' }
  const belowLimit = capturedTargetIsBelowLimit(target)
  return {
    left: `${position.left}%`,
    top: `${position.top}%`,
    '--sky-map-captured-pin-color': belowLimit ? '#ef4444' : undefined,
    '--sky-map-captured-pin-hover-color': belowLimit ? '#ff7a7a' : undefined,
    '--sky-map-captured-count-bg': belowLimit ? '#ef4444' : undefined
  }
}

function updateCapturedTargetPositions() {
  if (!settingsStore.skyMapShowCapturedTargets) {
    capturedTargetPositions.value = {}
    return
  }

  const projection = window.Celestial?.mapProjection
  const metrics = window.Celestial?.metrics?.()
  if (!projection || !metrics?.width || !metrics?.height) {
    capturedTargetPositions.value = {}
    return
  }

  const positions = {}
  for (const target of capturedTargets.value) {
    const point = projection(target.coordinates)
    if (!point || !Number.isFinite(point[0]) || !Number.isFinite(point[1])) continue
    positions[target.key] = {
      left: point[0] / metrics.width * 100,
      top: point[1] / metrics.height * 100
    }
  }
  capturedTargetPositions.value = positions
}

function updateMapOverlays() {
  updateSelectedTargetMarker()
  updateCapturedTargetPositions()
}

function stopOverlayTracking() {
  overlayTrackingActive = false
  canvasDragStartPoint = null
  canvasDragActive = false
  mapEl.value?.querySelector('canvas')?.classList.remove('is-dragging')
  clearTimeout(overlayTrackingTimer)
  overlayTrackingTimer = null
  if (overlayTrackingFrame) {
    cancelAnimationFrame(overlayTrackingFrame)
    overlayTrackingFrame = null
  }
  updateMapOverlays()
}

function startOverlayTracking() {
  if (overlayTrackingActive) return
  overlayTrackingActive = true

  const tick = () => {
    if (!overlayTrackingActive) return
    updateMapOverlays()
    overlayTrackingFrame = requestAnimationFrame(tick)
  }

  overlayTrackingFrame = requestAnimationFrame(tick)
}

function keepOverlayTrackingAlive() {
  startOverlayTracking()
  clearTimeout(overlayTrackingTimer)
  overlayTrackingTimer = setTimeout(stopOverlayTracking, 180)
}

function continueOverlayTracking() {
  if (!overlayTrackingActive) return
  clearTimeout(overlayTrackingTimer)
  overlayTrackingTimer = setTimeout(stopOverlayTracking, 180)
}

function pointerClientPoint(event) {
  const touch = event?.touches?.[0] || event?.changedTouches?.[0]
  const point = touch || event
  if (!Number.isFinite(point?.clientX) || !Number.isFinite(point?.clientY)) return null
  return { x: point.clientX, y: point.clientY }
}

function beginObjectImagePress(event) {
  const point = pointerClientPoint(event)
  if (!point) return
  objectImagePressStartedAt = performance.now()
  objectImagePressStartPoint = point
  objectImagePressMoved = false
}

function updateObjectImagePress(event) {
  if (!objectImagePressStartPoint) return
  const point = pointerClientPoint(event)
  if (!point) return
  if (
    Math.hypot(
      point.x - objectImagePressStartPoint.x,
      point.y - objectImagePressStartPoint.y
    ) > OBJECT_IMAGE_PRESS_MOVE_TOLERANCE
  ) {
    objectImagePressMoved = true
  }
}

function cancelObjectImagePress() {
  objectImagePressStartedAt = 0
  objectImagePressStartPoint = null
  objectImagePressMoved = false
}

function shouldOpenObjectImageFromPress(event) {
  updateObjectImagePress(event)
  const shouldOpen = Boolean(
    objectImagePressStartedAt &&
    !objectImagePressMoved &&
    performance.now() - objectImagePressStartedAt >= settingsStore.skyMapPhotoLongPressMs
  )
  cancelObjectImagePress()
  return shouldOpen
}

function startCanvasInteraction(event) {
  beginObjectImagePress(event)
  canvasDragStartPoint = pointerClientPoint(event)
  canvasDragActive = false
  startOverlayTracking()
}

function continueCanvasInteraction(event) {
  updateObjectImagePress(event)
  if (canvasDragStartPoint && !canvasDragActive) {
    const point = pointerClientPoint(event)
    if (
      point &&
      Math.hypot(point.x - canvasDragStartPoint.x, point.y - canvasDragStartPoint.y) > OBJECT_IMAGE_PRESS_MOVE_TOLERANCE
    ) {
      canvasDragActive = true
      mapEl.value?.querySelector('canvas')?.classList.add('is-dragging')
    }
  }
  continueOverlayTracking()
}

function cancelCanvasImagePress() {
  cancelObjectImagePress()
  keepOverlayTrackingAlive()
}

function selectCapturedTarget(target, event) {
  if (!target?.coordinates || !window.Celestial) return
  window.Celestial.rotate({ center: [target.coordinates[0], target.coordinates[1], 0] })
  selectedTarget.value = {
    coordinates: target.coordinates,
    label: target.label
  }
  clickCoordinates.value = formatCoordinates(target.coordinates[0], target.coordinates[1])
  nearestObject.value = `${target.label}: ${t('skyMap.capturedSessions', { count: target.sessions.length })}`
  updateFieldSize()
  requestAnimationFrame(() => {
    updateMapOverlays()
  })
  scheduleMapStateSave()
  if (shouldOpenObjectImageFromPress(event)) {
    showCapturedTargetPhoto(target)
  }
}

function starIndexKey(longitudeCell, latitudeCell) {
  return `${longitudeCell}:${latitudeCell}`
}

function ensureStarSpatialIndex() {
  const starData = window.Celestial?.starData
  if (!Array.isArray(starData) || indexedStarData === starData) return

  const nextIndex = new Map()
  const nextStarById = new Map()
  for (const feature of starData) {
    const [longitude, latitude] = feature?.geometry?.coordinates || []
    if (!Number.isFinite(longitude) || !Number.isFinite(latitude)) continue
    const longitudeCell = Math.floor(normalizeLongitude(longitude) / STAR_INDEX_CELL_SIZE)
    const latitudeCell = Math.floor((latitude + 90) / STAR_INDEX_CELL_SIZE)
    const key = starIndexKey(longitudeCell, latitudeCell)
    const cell = nextIndex.get(key)
    if (cell) cell.push(feature)
    else nextIndex.set(key, [feature])
    nextStarById.set(String(feature.id), feature)
  }

  starSpatialIndex = nextIndex
  starById = nextStarById
  indexedStarData = starData
}

function starsNearCoordinates(longitude, latitude, radiusDegrees) {
  ensureStarSpatialIndex()
  if (!indexedStarData) return []

  const longitudeRadius = Math.min(
    180,
    radiusDegrees / Math.max(Math.cos(latitude * Math.PI / 180), 0.05)
  )
  const minLatitudeCell = Math.max(0, Math.floor((latitude - radiusDegrees + 90) / STAR_INDEX_CELL_SIZE))
  const maxLatitudeCell = Math.min(35, Math.floor((latitude + radiusDegrees + 90) / STAR_INDEX_CELL_SIZE))
  const centerLongitudeCell = Math.floor(normalizeLongitude(longitude) / STAR_INDEX_CELL_SIZE)
  const longitudeCellRadius = Math.min(36, Math.ceil(longitudeRadius / STAR_INDEX_CELL_SIZE) + 1)
  const candidates = []

  for (let latitudeCell = minLatitudeCell; latitudeCell <= maxLatitudeCell; latitudeCell += 1) {
    for (let offset = -longitudeCellRadius; offset <= longitudeCellRadius; offset += 1) {
      const longitudeCell = (centerLongitudeCell + offset + 72) % 72
      const cell = starSpatialIndex.get(starIndexKey(longitudeCell, latitudeCell))
      if (cell) candidates.push(...cell)
    }
  }
  return candidates
}

function objectUnderPointer(pointerX, pointerY, logicalScaleX, logicalScaleY, coordinates) {
  const projection = window.Celestial?.mapProjection
  if (!projection) return null

  let nearest = null
  let screenDistance = Infinity
  const metrics = window.Celestial?.metrics?.()
  const hitRadiusDegrees = metrics?.scale
    ? 10 * Math.max(logicalScaleX, logicalScaleY) / metrics.scale * 180 / Math.PI
    : 5
  const visibleDsos = settingsStore.skyMapShowDSO ? window.Celestial?.dsoData || [] : []
  const visibleStars = starsNearCoordinates(coordinates[0], coordinates[1], hitRadiusDegrees)
    .filter(feature => feature.properties?.mag <= effectiveSkyMapStarLimit.value)
  const candidates = [
    ...visibleDsos.map(feature => ({ feature, type: 'dso' })),
    ...visibleStars.map(feature => ({ feature, type: 'star' }))
  ]
  for (const candidate of candidates) {
    const { feature } = candidate
    const [lon, lat] = feature?.geometry?.coordinates || []
    if (typeof lon !== 'number' || typeof lat !== 'number') continue
    const point = projection([lon, lat])
    if (!point || !Number.isFinite(point[0]) || !Number.isFinite(point[1])) continue
    const candidateDistance = Math.hypot(
      (point[0] - pointerX) / logicalScaleX,
      (point[1] - pointerY) / logicalScaleY
    )
    if (candidateDistance < screenDistance) {
      nearest = candidate
      screenDistance = candidateDistance
    }
  }
  return nearest && screenDistance <= 10 ? { ...nearest, screenDistance } : null
}

function formatMagnitude(magnitude) {
  if (!Number.isFinite(Number(magnitude))) return ''
  return `${Number(Number(magnitude).toFixed(2))}m`
}

function formatRaClassic(raDegrees) {
  const normalizedHours = ((Number(raDegrees) / 15) % 24 + 24) % 24
  const totalTenths = Math.round(normalizedHours * 36000) % 864000
  const hours = Math.floor(totalTenths / 36000)
  const minutes = Math.floor((totalTenths % 36000) / 600)
  const seconds = (totalTenths % 600) / 10
  return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${seconds.toFixed(1).padStart(4, '0')}`
}

function formatDecClassic(decDegrees) {
  const value = Math.max(-90, Math.min(90, Number(decDegrees)))
  const sign = value < 0 ? '-' : '+'
  const totalTenths = Math.round(Math.abs(value) * 36000)
  const degrees = Math.floor(totalTenths / 36000)
  const minutes = Math.floor((totalTenths % 36000) / 600)
  const seconds = (totalTenths % 600) / 10
  return `${sign}${String(degrees).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${seconds.toFixed(1).padStart(4, '0')}`
}

function formatCoordinates(ra, dec) {
  return t('skyMap.coordinates', {
    ra: Number(ra).toFixed(2),
    dec: Number(dec).toFixed(2),
    raClassic: formatRaClassic(ra),
    decClassic: formatDecClassic(dec)
  })
}

function formatHitObject(hit) {
  const feature = hit.feature
  const magnitude = formatMagnitude(feature.properties?.mag)

  if (hit.type === 'star') {
    const names = window.Celestial?.starNames?.[feature.id]
    const catalogId = String(names?.hip || `HIP ${feature.id}`).replace(/\s+/g, ' ').trim()
    const name = names?.[locale.value] || names?.name || names?.desig || ''
    return [catalogId, name, magnitude].filter(Boolean).join(', ')
  }

  const catalogId = String(feature.id || '').trim()
  const designation = String(feature.properties?.desig || feature.properties?.name || '').trim()
  const distinctDesignation = designation && designation !== catalogId ? designation : ''
  const commonName = String(feature.properties?.common_name || '').trim()
  return [catalogId || designation || 'DSO', distinctDesignation, commonName, magnitude]
    .filter(Boolean)
    .join(', ')
}

function normalizeSearchValue(value) {
  const normalized = String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[-_]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .toUpperCase()

  return normalized
    .replace(/^М(?=\s*\d)/, 'M')
    .replace(/^(\d+)\.$/, '$1')
    .replace(/^([A-Z]+\s*\d+)\.$/, '$1')
}

function compactSearchValue(value) {
  return normalizeSearchValue(value).replace(/\s+/g, '')
}

function searchMatchScore(query, alias) {
  const normalizedAlias = normalizeSearchValue(alias)
  const compactQuery = compactSearchValue(query)
  const compactAlias = compactSearchValue(alias)
  if (!normalizedAlias || !compactQuery) return 0
  if (compactAlias === compactQuery) return 1000
  if (compactAlias.startsWith(compactQuery)) return 700
  if (normalizedAlias.includes(normalizeSearchValue(query))) return 350
  return 0
}

function addSearchResult(results, type, feature, score) {
  if (!feature || score <= 0) return
  const key = `${type}:${feature.id}`
  const existing = results.get(key)
  if (existing && existing.score >= score) return
  results.set(key, {
    key,
    type,
    feature,
    score,
    title: formatHitObject({ type, feature })
  })
}

function catalogItemToFeature(item) {
  const ra = Number(item.ra_decimal)
  const dec = Number(item.dec_decimal)
  if (!Number.isFinite(ra) || !Number.isFinite(dec)) return null
  const designation = `${item.catalog || ''} ${item.number || ''}`.trim()
  const feature = {
    type: 'Feature',
    id: designation || item.name,
    properties: {
      catalog_id: item.id,
      catalog: item.catalog,
      catalog_number: item.number,
      desig: designation || item.name,
      common_name: item.common_name,
      mag: item.magnitude,
      type: item.object_type
    },
    geometry: {
      type: 'Point',
      coordinates: [ra * 15, dec]
    }
  }
  feature.properties.customStyle = customCatalogStyle(feature)
  return feature
}

async function refreshSearchResults() {
  const query = normalizeSearchValue(searchQuery.value)
  const requestId = ++searchRequestId
  if (!query) {
    searchResults.value = []
    searchLoading.value = false
    return
  }

  searchLoading.value = true

  ensureStarSpatialIndex()
  const results = new Map()

  const hipMatch = query.match(/^(?:HIP\s*)?(\d+)$/)
  if (hipMatch) {
    addSearchResult(results, 'star', starById.get(hipMatch[1]), query.startsWith('HIP') ? 1000 : 600)
  }

  if (query.length >= 2) {
    for (const [id, names] of Object.entries(window.Celestial?.starNames || {})) {
      const aliases = Object.entries(names || {})
        .filter(([key]) => key !== 'c')
        .map(([, value]) => value)
      const score = Math.max(...aliases.map(alias => searchMatchScore(query, alias)))
      addSearchResult(results, 'star', starById.get(id), score)
    }
  }

  try {
    const response = await axios.get('/api/v1/catalog/search', {
      params: { q: query, limit: 20 }
    })
    if (requestId !== searchRequestId) return
    response.data.forEach((item, index) => {
      addSearchResult(results, 'dso', catalogItemToFeature(item), 3000 - index)
    })
  } catch (error) {
    console.error('[SkyMap] Catalog search failed:', error)
  } finally {
    if (requestId === searchRequestId) searchLoading.value = false
  }

  if (requestId !== searchRequestId) return
  searchResults.value = [...results.values()]
    .sort((a, b) => b.score - a.score || Number(a.feature.properties?.mag) - Number(b.feature.properties?.mag))
    .slice(0, 12)
}

function searchResultTitle(result) {
  return String(result?.feature?.id || result?.title || '').trim()
}

function searchResultDetails(result) {
  const title = String(result?.title || '').trim()
  const primary = searchResultTitle(result)
  if (!title || title === primary) return ''
  return title.startsWith(`${primary}, `) ? title.slice(primary.length + 2) : title
}

function objectTargetFieldWidth(result) {
  if (result.type === 'star') return 2
  const dimensions = String(result.feature.properties?.dim || '')
    .split(/[^\d.]+/)
    .map(Number)
    .filter(Number.isFinite)
  const largestDimensionDegrees = dimensions.length ? Math.max(...dimensions) / 60 : 0
  if (largestDimensionDegrees) return Math.max(1, largestDimensionDegrees * 2.4)

  const objectType = String(result.feature.properties?.type || '').toLowerCase()
  if (objectType.includes('neb') || objectType.includes('cl+n')) return 5
  if (objectType.includes('cluster') || objectType.includes('ocl') || objectType.includes('gcl')) return 3
  return 2
}

function updateSelectedTargetMarker() {
  const coordinates = selectedTarget.value?.coordinates
  const projection = window.Celestial?.mapProjection
  const metrics = window.Celestial?.metrics?.()
  if (!coordinates || !projection || !metrics?.width || !metrics?.height) {
    selectedTargetStyle.value = { display: 'none' }
    return
  }

  const point = projection(coordinates)
  if (!point || !Number.isFinite(point[0]) || !Number.isFinite(point[1])) {
    selectedTargetStyle.value = { display: 'none' }
    return
  }

  selectedTargetStyle.value = {
    left: `${point[0] / metrics.width * 100}%`,
    top: `${point[1] / metrics.height * 100}%`
  }
}

function showObjectImage(hit) {
  const [ra, dec] = hit?.feature?.geometry?.coordinates || []
  if (!Number.isFinite(ra) || !Number.isFinite(dec)) return
  const skyViewImage = skyViewImageData(ra, dec)

  const target = capturedObjectTarget(hit)
  const localItems = capturedTargetPhotoItems(target, skyViewImage)
  if (localItems.length) {
    openObjectImageItems(localItems, 0)
    return
  }

  openObjectImageItems([{
    title: formatHitObject(hit),
    url: skyViewImage.url,
    creditKey: skyViewImage.creditKey,
    fallbackUrl: '',
    fallbackCreditKey: ''
  }], 0)
}

function showCapturedTargetPhoto(target) {
  const [ra, dec] = target?.coordinates || []
  if (!Number.isFinite(ra) || !Number.isFinite(dec)) return

  const skyViewImage = skyViewImageData(ra, dec)
  const localItems = capturedTargetPhotoItems(target, skyViewImage)
  if (!localItems.length) return

  openObjectImageItems(localItems, 0)
}

function openObjectImageItems(items, index = 0) {
  objectImageItems.value = items
  objectImageIndex.value = Math.min(Math.max(index, 0), items.length - 1)
  applyObjectImageItem()
  objectImageDialog.value = true
}

function applyObjectImageItem() {
  const item = objectImageItems.value[objectImageIndex.value]
  if (!item) return
  objectImageTitle.value = item.title
  objectImageUrl.value = item.url
  objectImageLoading.value = true
  objectImageError.value = false
  objectImageCreditKey.value = item.creditKey
  objectImageFallbackUrl.value = item.fallbackUrl
  objectImageFallbackCreditKey.value = item.fallbackCreditKey
}

function showPreviousObjectImage() {
  if (objectImageIndex.value <= 0) return
  objectImageIndex.value -= 1
  applyObjectImageItem()
}

function showNextObjectImage() {
  if (objectImageIndex.value >= objectImageItems.value.length - 1) return
  objectImageIndex.value += 1
  applyObjectImageItem()
}

function onObjectImageError() {
  if (objectImageFallbackUrl.value && objectImageUrl.value !== objectImageFallbackUrl.value) {
    objectImageUrl.value = objectImageFallbackUrl.value
    objectImageCreditKey.value = objectImageFallbackCreditKey.value
    objectImageFallbackUrl.value = ''
    objectImageFallbackCreditKey.value = ''
    objectImageLoading.value = true
    objectImageError.value = false
    return
  }
  objectImageLoading.value = false
  objectImageError.value = true
}

function selectSearchResult(result) {
  if (!result?.feature || !window.Celestial) return
  const [longitude, latitude] = result.feature.geometry?.coordinates || []
  if (!Number.isFinite(longitude) || !Number.isFinite(latitude)) return

  window.Celestial.rotate({ center: [longitude, latitude, 0] })
  const metrics = window.Celestial.metrics?.()
  const currentZoom = window.Celestial.zoomBy()
  if (metrics?.scale && Number.isFinite(currentZoom)) {
    const currentFieldWidth = metrics.width / metrics.scale * 180 / Math.PI
    const desiredZoom = clampedSkyMapZoom(currentZoom * currentFieldWidth / objectTargetFieldWidth(result))
    window.Celestial.zoomBy(desiredZoom / currentZoom)
    syncSkyMapZoomSlider(desiredZoom)
  }

  selectedTarget.value = {
    coordinates: [longitude, latitude],
    label: String(result.feature.id || result.title || '').trim()
  }

  clickCoordinates.value = formatCoordinates(longitude, latitude)
  nearestObject.value = t('skyMap.nearestObject', { object: formatHitObject(result) })
  if (settingsStore.skyMapAutoShowImageOnSearch) {
    showObjectImage(result)
  }
  searchResultsOpen.value = false
  updateFieldSize()
  requestAnimationFrame(updateSelectedTargetMarker)
  scheduleMapStateSave()
}

function onCanvasClick(event) {
  selectedTarget.value = null
  const rect = event.currentTarget.getBoundingClientRect()
  const metrics = window.Celestial?.metrics?.()
  const logicalScaleX = (metrics?.width || rect.width) / rect.width
  const logicalScaleY = (metrics?.height || rect.height) / rect.height
  const pointerX = (event.clientX - rect.left) * logicalScaleX
  const pointerY = (event.clientY - rect.top) * logicalScaleY
  const coordinates = window.Celestial?.mapProjection?.invert?.([
    pointerX,
    pointerY
  ])
  if (!coordinates) {
    console.info('[SkyMap click]', {
      canvas: { x: pointerX, y: pointerY, logicalScaleX, logicalScaleY },
      coordinates: null,
      object: null,
      reason: 'outside projection'
    })
    clickCoordinates.value = t('skyMap.outsideProjection')
    nearestObject.value = ''
    return
  }

  const [ra, dec] = coordinates
  clickCoordinates.value = formatCoordinates(ra, dec)
  const hit = objectUnderPointer(pointerX, pointerY, logicalScaleX, logicalScaleY, coordinates)
  if (!hit) {
    console.info('[SkyMap click]', {
      canvas: { x: pointerX, y: pointerY, logicalScaleX, logicalScaleY },
      coordinates: { ra, dec },
      object: null
    })
    nearestObject.value = t('skyMap.objectNotFound')
    return
  }

  const object = formatHitObject(hit)
  console.info('[SkyMap click]', {
    canvas: { x: pointerX, y: pointerY, logicalScaleX, logicalScaleY },
    coordinates: { ra, dec },
    object,
    distancePx: hit.screenDistance
  })
  nearestObject.value = t('skyMap.nearestObject', {
    object
  })
  if (shouldOpenObjectImageFromPress(event)) {
    showObjectImage(hit)
  }
}

function bindCanvasClick() {
  const canvas = mapEl.value?.querySelector('canvas')
  if (!canvas) return
  canvas.removeEventListener('click', onCanvasClick)
  canvas.addEventListener('click', onCanvasClick)
  canvas.removeEventListener('mousedown', startCanvasInteraction)
  canvas.addEventListener('mousedown', startCanvasInteraction)
  canvas.removeEventListener('touchstart', startCanvasInteraction)
  canvas.addEventListener('touchstart', startCanvasInteraction, { passive: true })
  canvas.removeEventListener('mousemove', continueCanvasInteraction)
  canvas.addEventListener('mousemove', continueCanvasInteraction)
  canvas.removeEventListener('touchmove', continueCanvasInteraction)
  canvas.addEventListener('touchmove', continueCanvasInteraction, { passive: true })
  canvas.removeEventListener('mouseup', scheduleMapStateSave)
  canvas.addEventListener('mouseup', scheduleMapStateSave)
  canvas.removeEventListener('touchend', scheduleMapStateSave)
  canvas.addEventListener('touchend', scheduleMapStateSave)
  canvas.removeEventListener('mouseup', stopOverlayTracking)
  canvas.addEventListener('mouseup', stopOverlayTracking)
  canvas.removeEventListener('mouseleave', stopOverlayTracking)
  canvas.addEventListener('mouseleave', stopOverlayTracking)
  canvas.removeEventListener('touchend', stopOverlayTracking)
  canvas.addEventListener('touchend', stopOverlayTracking)
  canvas.removeEventListener('touchcancel', stopOverlayTracking)
  canvas.addEventListener('touchcancel', stopOverlayTracking)
  canvas.removeEventListener('wheel', scheduleMapStateSave)
  canvas.addEventListener('wheel', scheduleMapStateSave, { passive: true })
  canvas.removeEventListener('wheel', cancelCanvasImagePress)
  canvas.addEventListener('wheel', cancelCanvasImagePress, { passive: true })
}

function formatFieldSize(widthDegrees, heightDegrees) {
  const largestDimension = Math.max(widthDegrees, heightDegrees)
  const unitMultiplier = largestDimension >= 1 ? 1 : largestDimension >= 1 / 60 ? 60 : 3600
  const unit = largestDimension >= 1 ? '°' : largestDimension >= 1 / 60 ? '′' : '″'
  const width = widthDegrees * unitMultiplier
  const height = heightDegrees * unitMultiplier
  const decimals = Math.max(width, height) >= 10 ? 0 : 1

  return `${width.toFixed(decimals)}${unit} × ${height.toFixed(decimals)}${unit}`
}

function updateFieldSize() {
  const metrics = window.Celestial?.metrics?.()
  if (!metrics || !Number.isFinite(metrics.scale) || metrics.scale <= 0) return

  const widthDegrees = Math.min(360, metrics.width / metrics.scale * 180 / Math.PI)
  const heightDegrees = Math.min(180, metrics.height / metrics.scale * 180 / Math.PI)
  fieldSize.value = formatFieldSize(widthDegrees, heightDegrees)
}

function setZoomLevel3() {
  if (!celestialReady || !window.Celestial) return
  applySkyMapZoom(3)
  syncSkyMapZoomSlider(3)
}

function saveMapState() {
  if (!celestialReady || !window.Celestial) return
  const center = window.Celestial.rotate()
  const zoom = window.Celestial.zoomBy()
  console.log('[SkyMap] zoom:', zoom)
  if (Array.isArray(center) && center.length >= 2) {
    settingsStore.setSkyMapCenter(center.map(value => Number(value.toFixed(6))))
  }
  if (Number.isFinite(zoom)) settingsStore.setSkyMapZoom(Number(zoom.toFixed(6)))
  syncSkyMapZoomSlider(zoom)
  if (syncEffectiveSkyMapStarLimit({ reload: true })) return
  updateFieldSize()
  updateMapOverlays()
}

function scheduleMapStateSave() {
  clearTimeout(saveMapStateTimer)
  saveMapStateTimer = setTimeout(saveMapState, 400)
}

function centerCanvas() {
  requestAnimationFrame(() => {
    const container = mapEl.value
    const canvas = container?.querySelector('canvas')
    if (!container || !canvas) return

    container.style.setProperty('height', '100%', 'important')
    canvas.style.setProperty('width', '100%', 'important')
    canvas.style.setProperty('height', '100%', 'important')
    canvas.style.setProperty('margin', '0', 'important')
    updateFieldSize()
    updateMapOverlays()
  })
}

function stopPlanetAnimation() {
  if (!planetTimer) return
  clearInterval(planetTimer)
  planetTimer = null
}

function startPlanetAnimation() {
  stopPlanetAnimation()
  if (!settingsStore.skyMapAnimatePlanets || !settingsStore.skyMapShowPlanets) return
  planetTimer = setInterval(() => {
    const next = new Date(selectedDate().getTime() + 5 * 60 * 1000)
    settingsStore.setSkyMapDateTime(toLocalDateTimeValue(next))
  }, 1200)
}

function removeSkyMapTransitionCover() {
  clearTimeout(skyMapTransitionTimer)
  skyMapTransitionTimer = null
  const cover = skyMapTransitionCover
  if (!cover) return

  cover.classList.add('is-fading')
  skyMapTransitionCover = null
  setTimeout(() => cover.remove(), 180)
}

function scheduleSkyMapTransitionCoverRemoval() {
  clearTimeout(skyMapTransitionTimer)
  skyMapTransitionTimer = setTimeout(removeSkyMapTransitionCover, 20)
}

function createSkyMapTransitionCover() {
  const container = mapEl.value
  const canvas = container?.querySelector('canvas')
  if (!container || !canvas) return

  try {
    const image = document.createElement('img')
    image.className = 'sky-map-transition-cover'
    image.alt = ''
    image.decoding = 'async'
    image.src = canvas.toDataURL('image/png')

    skyMapTransitionCover?.remove()
    skyMapTransitionCover = image
    container.appendChild(image)
  } catch (error) {
    console.warn('[SkyMap] Failed to create transition cover:', error)
  }
}

function reloadSkyMap() {
  if (!celestialReady || !window.Celestial) return
  const currentCenter = window.Celestial.rotate()
  const currentZoom = window.Celestial.zoomBy()

  createSkyMapTransitionCover()
  window.Celestial.customDsoStyle = customCatalogStyle
  window.Celestial.onCatalogData = () => {
    refreshSearchResults()
    scheduleSkyMapTransitionCoverRemoval()
  }
  window.Celestial.reload(buildConfig())
  if (Array.isArray(currentCenter) && currentCenter.length >= 2) {
    window.Celestial.rotate({ center: currentCenter })
  }
  if (Number.isFinite(currentZoom) && currentZoom > 1) {
    const reloadedZoom = window.Celestial.zoomBy()
    if (Number.isFinite(reloadedZoom) && reloadedZoom > 0) {
      window.Celestial.zoomBy(currentZoom / reloadedZoom)
    }
  }
  syncSkyMapZoomSlider(currentZoom)
  bindCanvasClick()
  centerCanvas()
  updateCapturedTargetPositions()
  startPlanetAnimation()
  scheduleSkyMapTransitionCoverRemoval()
}

function syncEffectiveSkyMapStarLimit({ reload = false, force = false } = {}) {
  const nextLimit = skyMapStarLimitForZoom(
    currentSkyMapZoom(),
    settingsStore.skyMapStarLimit,
    force ? null : effectiveSkyMapStarLimit.value
  )
  if (nextLimit === effectiveSkyMapStarLimit.value) return false

  effectiveSkyMapStarLimit.value = nextLimit
  if (reload) reloadSkyMap()
  return true
}

function renderMap() {
  window.Celestial.customDsoStyle = customCatalogStyle
  window.Celestial.onCatalogData = refreshSearchResults
  const savedZoom = Number.isFinite(settingsStore.skyMapZoom) ? settingsStore.skyMapZoom : 1
  effectiveSkyMapStarLimit.value = skyMapStarLimitForZoom(savedZoom, settingsStore.skyMapStarLimit)
  window.Celestial.display(buildConfig())
  if (savedZoom > 1) window.Celestial.zoomBy(savedZoom)
  syncSkyMapZoomSlider(savedZoom)
  celestialReady = true
  updateFieldSize()
  updateCapturedTargetPositions()
  applyDateTime()
  bindCanvasClick()
  mapEl.value?.removeEventListener('click', scheduleMapStateSave)
  mapEl.value?.addEventListener('click', scheduleMapStateSave)
  centerCanvas()
  startPlanetAnimation()
}

async function initCelestial() {
  ensureCss('/vendor/celestial/celestial.css')
  await loadScript('/vendor/celestial/lib/d3.min.js')
  await loadScript('/vendor/celestial/lib/d3.geo.projection.min.js')
  await loadScript('/vendor/celestial/celestial.min.js')
  renderMap()
}

watch(
  () => [
    skyMapTheme.value,
    settingsStore.skyMapStarLimit,
    settingsStore.skyMapShowGrid,
    settingsStore.skyMapShowConstellations,
    settingsStore.skyMapShowConstellationBounds,
    settingsStore.skyMapShowDSO,
    settingsStore.skyMapShowStarLabels,
    settingsStore.skyMapShowDSOLabels,
    settingsStore.skyMapShowPlanets,
    JSON.stringify(settingsStore.skyMapCatalogColors || {}),
    JSON.stringify(settingsStore.skyMapVisibleCatalogs || null)
  ],
  () => {
    if (!celestialReady) return
    syncEffectiveSkyMapStarLimit({ force: true })
    reloadSkyMap()
  }
)

watch(skyMapZoomSlider, (value) => {
  if (syncingSkyMapZoomSlider) return
  applySkyMapZoom(sliderValueToZoom(value))
})

watch(
  () => [
    settingsStore.skyMapShowCapturedTargets,
    settingsStore.skyMapStarLimit,
    sessionStore.items.length,
    JSON.stringify(sessionStore.items.map(session => [
      session.id,
      session.catalog_object_id,
      session.object_name,
      session.ra,
      session.dec,
      session.start_time,
      session.catalog_object?.id,
      session.catalog_object?.magnitude
    ]))
  ],
  () => {
    resolveCapturedTargetCatalogObjects()
    requestAnimationFrame(updateCapturedTargetPositions)
  }
)

watch(() => settingsStore.skyMapDateTime, () => {
  if (celestialReady) applyDateTime()
})

watch(locale, () => {
  if (!celestialReady || !window.Celestial) return
  window.Celestial.setLanguage(celestialLanguage())
  window.Celestial.redraw()
  refreshSearchResults()
})

watch(() => settingsStore.skyMapAnimatePlanets, () => {
  if (celestialReady) startPlanetAnimation()
})

watch(searchQuery, () => {
  searchResultsOpen.value = Boolean(searchQuery.value.trim())
  clearTimeout(searchTimer)
  searchTimer = setTimeout(refreshSearchResults, 120)
})

onMounted(() => {
  resizeObserver = new ResizeObserver(centerCanvas)
  if (mapEl.value?.parentElement) resizeObserver.observe(mapEl.value.parentElement)
  sessionStore.fetchSessions()
    .then(() => {
      resolveCapturedTargetCatalogObjects()
      requestAnimationFrame(updateCapturedTargetPositions)
    })
    .catch((error) => console.error('[SkyMap] Failed to load sessions:', error))
  initCelestial().catch((error) => {
    console.error(error)
    nearestObject.value = t('skyMap.loadError')
  })
})

onBeforeUnmount(() => {
  stopPlanetAnimation()
  clearTimeout(saveMapStateTimer)
  clearTimeout(searchTimer)
  clearTimeout(skyMapTransitionTimer)
  stopOverlayTracking()
  saveMapState()
  resizeObserver?.disconnect()
  if (window.Celestial) window.Celestial.onCatalogData = null
  skyMapTransitionCover?.remove()
  skyMapTransitionCover = null
  const canvas = mapEl.value?.querySelector('canvas')
  canvas?.removeEventListener('click', onCanvasClick)
  canvas?.removeEventListener('mousedown', startCanvasInteraction)
  canvas?.removeEventListener('touchstart', startCanvasInteraction)
  canvas?.removeEventListener('mousemove', continueCanvasInteraction)
  canvas?.removeEventListener('touchmove', continueCanvasInteraction)
  canvas?.removeEventListener('mouseup', scheduleMapStateSave)
  canvas?.removeEventListener('touchend', scheduleMapStateSave)
  canvas?.removeEventListener('mouseup', stopOverlayTracking)
  canvas?.removeEventListener('mouseleave', stopOverlayTracking)
  canvas?.removeEventListener('touchend', stopOverlayTracking)
  canvas?.removeEventListener('touchcancel', stopOverlayTracking)
  canvas?.removeEventListener('wheel', scheduleMapStateSave)
  canvas?.removeEventListener('wheel', cancelCanvasImagePress)
  mapEl.value?.removeEventListener('click', scheduleMapStateSave)
})
</script>

<style scoped>
.sky-map-page {
  height: calc(100vh - 64px);
  min-height: 480px;
}

.sky-map-row,
.sky-map-column,
.sky-map-box {
  height: 100%;
}

.sky-map-box {
  position: relative;
  width: 100%;
  overflow: hidden;
  border: 1px solid var(--astro-card-border);
  border-radius: 10px;
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.22);
}

#celestial-map.sky-map-canvas {
  position: relative;
  display: block;
  width: 100%;
  height: 100%;
  min-width: 0;
  overflow: hidden;
}

.sky-map-canvas :deep(canvas) {
  display: block;
  width: 100% !important;
  height: 100% !important;
  margin: 0 !important;
  flex: 0 0 auto;
  cursor: default !important;
}

.sky-map-canvas :deep(canvas:active) {
  cursor: default !important;
}

.sky-map-canvas :deep(canvas.is-dragging) {
  cursor: grabbing !important;
}

.sky-map-transition-cover {
  position: absolute;
  inset: 0;
  z-index: 12;
  width: 100%;
  height: 100%;
  object-fit: fill;
  opacity: 1;
  pointer-events: none;
  transition: opacity 20ms ease;
}

.sky-map-transition-cover.is-fading {
  opacity: 0;
}

.sky-map-zoom-slider-panel {
  position: absolute;
  top: 14px;
  left: 68px;
  z-index: 22;
  display: grid;
  grid-template-columns: 28px minmax(72px, 1fr) 48px 48px;
  gap: 6px;
  align-items: center;
  width: min(260px, calc(100% - 760px));
  min-height: 44px;
  padding: 0 12px;
  color: #f4f7ff;
  background: rgba(24, 31, 46, 0.82);
  border: 1px solid rgba(130, 157, 230, 0.34);
  border-radius: 8px;
  box-shadow:
    0 10px 24px rgba(0, 0, 0, 0.24),
    inset 0 1px 0 rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(18px) saturate(1.12);
  -webkit-backdrop-filter: blur(18px) saturate(1.12);
}

.sky-map-zoom-slider-panel--light {
  color: #41537b;
  background: #f8f9fb;
  border-color: rgba(106, 121, 151, 0.28);
  box-shadow:
    0 10px 24px rgba(35, 42, 58, 0.16),
    inset 0 1px 0 rgba(255, 255, 255, 0.88);
}

.sky-map-catalog-indicator {
  position: absolute;
  top: 14px;
  left: 342px;
  z-index: 22;
  width: 58px;
  height: 44px;
  display: grid;
  place-items: center;
  padding: 0;
  color: #f4f7ff;
  background: rgba(24, 31, 46, 0.82);
  border: 1px solid rgba(130, 157, 230, 0.34);
  border-radius: 8px;
  box-shadow:
    0 10px 24px rgba(0, 0, 0, 0.24),
    inset 0 1px 0 rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(18px) saturate(1.12);
  -webkit-backdrop-filter: blur(18px) saturate(1.12);
  font: 700 14px/1 Arial, sans-serif;
  opacity: 1;
  pointer-events: none;
  text-align: center;
  text-shadow: 0 0 14px rgba(116, 151, 240, 0.45);
}

.sky-map-catalog-indicator--light {
  color: #41537b;
  background: #f8f9fb;
  border-color: rgba(106, 121, 151, 0.28);
  box-shadow:
    0 10px 24px rgba(35, 42, 58, 0.16),
    inset 0 1px 0 rgba(255, 255, 255, 0.88);
  text-shadow: none;
}

.sky-map-zoom-slider {
  min-width: 0;
}

.sky-map-zoom-slider :deep(.v-input__control) {
  min-height: 32px;
}

.sky-map-zoom-slider :deep(.v-slider.v-input--horizontal) {
  margin-inline: 0;
}

.sky-map-zoom-slider-bound {
  font-size: 12px;
  font-weight: 700;
  line-height: 1;
  opacity: 0.82;
  white-space: nowrap;
}

.sky-map-zoom-slider-value {
  color: var(--astro-primary);
  font-size: 12px;
  font-weight: 800;
  line-height: 1;
  text-align: center;
  white-space: nowrap;
}

.sky-map-zoom-slider-bound:last-child {
  text-align: right;
}

@media (max-width: 1180px) {
  .sky-map-zoom-slider-panel {
    width: 230px;
  }

  .sky-map-catalog-indicator {
    left: 312px;
  }
}

@media (max-width: 960px) {
  .sky-map-zoom-slider-panel {
    top: 214px;
    left: 14px;
    width: min(240px, calc(100% - 100px));
  }

  .sky-map-catalog-indicator {
    top: 214px;
    left: min(268px, calc(100% - 72px));
  }
}

.sky-map-captured-layer {
  position: absolute;
  inset: 0;
  z-index: 18;
  pointer-events: none;
}

.sky-map-captured-pin {
  position: absolute;
  display: inline-flex;
  width: 32px;
  height: 32px;
  align-items: center;
  justify-content: center;
  padding: 0;
  color: var(--sky-map-captured-pin-color, #f8c14a);
  background: transparent;
  border: 0;
  cursor: pointer;
  filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.72));
  pointer-events: auto;
  transform: translate(-50%, -100%);
}

.sky-map-captured-pin--light {
  color: var(--sky-map-captured-pin-color, #7c4f00);
  filter: drop-shadow(0 1px 1px rgba(255, 255, 255, 0.72)) drop-shadow(0 2px 2px rgba(31, 42, 68, 0.34));
}

.sky-map-captured-pin:hover,
.sky-map-captured-pin:focus-visible {
  color: var(--sky-map-captured-pin-hover-color, #ffd978);
  outline: none;
  transform: translate(-50%, -100%) scale(1.12);
}

.sky-map-captured-pin--light:hover,
.sky-map-captured-pin--light:focus-visible {
  color: var(--sky-map-captured-pin-hover-color, #5f3f00);
}

.sky-map-captured-count {
  position: absolute;
  right: -2px;
  top: -4px;
  min-width: 16px;
  height: 16px;
  padding: 0 4px;
  color: #161b26;
  background: var(--sky-map-captured-count-bg, #ffd978);
  border: 1px solid rgba(22, 27, 38, 0.52);
  border-radius: 999px;
  font-size: 10px;
  font-weight: 700;
  line-height: 14px;
  text-align: center;
}

.sky-map-captured-pin--light .sky-map-captured-count {
  color: #fffaf0;
  background: var(--sky-map-captured-count-bg, #7c4f00);
  border-color: rgba(255, 255, 255, 0.76);
}

.sky-map-target-marker {
  position: absolute;
  z-index: 19;
  width: 0;
  height: 0;
  pointer-events: none;
}

.sky-map-target-crosshair {
  position: absolute;
  left: -6.5px;
  top: -6.5px;
  width: 13px;
  height: 13px;
  border: 1px solid #ffca55;
  border-radius: 50%;
  box-shadow: 0 0 0 1px rgba(3, 7, 15, 0.72), 0 0 9px rgba(255, 202, 85, 0.58);
}

.sky-map-target-crosshair::before,
.sky-map-target-crosshair::after {
  position: absolute;
  content: '';
  background: #ffca55;
  box-shadow: 0 0 2px rgba(3, 7, 15, 0.9);
}

.sky-map-target-crosshair::before {
  left: 5px;
  top: -4px;
  width: 1px;
  height: 18px;
}

.sky-map-target-crosshair::after {
  left: -4px;
  top: 5px;
  width: 18px;
  height: 1px;
}

.sky-map-target-label {
  position: absolute;
  left: 12px;
  top: -11px;
  padding: 3px 7px;
  color: #fff4cf;
  background: rgba(10, 14, 24, 0.84);
  border: 1px solid rgba(255, 202, 85, 0.52);
  border-radius: 5px;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.25;
  white-space: nowrap;
}

.sky-map-info {
  position: absolute;
  right: 12px;
  top: 12px;
  z-index: 20;
  width: min(520px, calc(100% - 24px));
  padding: 16px;
  border: 1px solid var(--astro-card-border);
  border-radius: 10px !important;
  overflow: hidden;
}

.sky-map-search-panel {
  position: absolute;
  top: 12px;
  left: min(50%, calc(100% - 836px));
  z-index: 21;
  width: min(560px, calc(100% - 144px));
  padding: 0;
  background: transparent !important;
  border-radius: 10px !important;
  box-shadow: none !important;
  transform: translateX(-50%);
}

.sky-map-search {
  border: 1px solid var(--astro-card-border);
  border-radius: 10px;
  color: var(--astro-text);
  overflow: hidden;
  transition: box-shadow 200ms ease;
}

.sky-map-search-panel--dark .sky-map-search {
  color: var(--astro-text) !important;
  background: #232b3d;
  border-color: var(--astro-card-border) !important;
  box-shadow: 0 22px 60px rgba(0, 0, 0, 0.38);
}

.sky-map-search-panel--light .sky-map-search {
  color: var(--astro-text) !important;
  background: #f8f9fb;
  border-color: var(--astro-card-border) !important;
  box-shadow: 0 22px 56px rgba(35, 42, 58, 0.20);
}

.sky-map-search :deep(.v-field) {
  color: var(--astro-text) !important;
  background: transparent !important;
  border-radius: 10px !important;
}

.sky-map-search :deep(.v-field__outline) {
  color: rgba(132, 143, 160, 0.24) !important;
}

.sky-map-search :deep(.v-field:hover .v-field__outline) {
  color: rgba(74, 116, 223, 0.40) !important;
}

.sky-map-search :deep(.v-field--focused .v-field__outline) {
  color: rgba(132, 143, 160, 0.24) !important;
}

.sky-map-search :deep(input) {
  color: var(--astro-text) !important;
}

.sky-map-search :deep(input::placeholder) {
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.sky-map-search :deep(.v-icon) {
  color: var(--astro-icon) !important;
}

.sky-map-search-panel--dark .sky-map-search :deep(.v-field__outline),
.sky-map-search-panel--dark .sky-map-search :deep(.v-field--focused .v-field__outline) {
  color: rgba(190, 202, 232, 0.20) !important;
}

.sky-map-search-panel--dark .sky-map-search :deep(.v-field:hover .v-field__outline) {
  color: rgba(190, 202, 232, 0.34) !important;
}

.sky-map-search-panel--light .sky-map-search :deep(.v-field__outline),
.sky-map-search-panel--light .sky-map-search :deep(.v-field--focused .v-field__outline) {
  color: rgba(106, 121, 151, 0.24) !important;
}

.sky-map-search-panel--light .sky-map-search :deep(.v-field:hover .v-field__outline) {
  color: rgba(74, 116, 223, 0.40) !important;
}

.sky-map-search-results {
  margin-top: 16px;
  padding: 8px 0;
  max-height: min(480px, calc(100vh - 170px));
  overflow-y: auto;
  color: var(--astro-text);
  border: 1px solid var(--astro-card-border);
  border-radius: 12px;
  box-shadow: 0 22px 60px rgba(0, 0, 0, 0.38);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
}

.sky-map-search-results--dark {
  background:
    radial-gradient(circle at 10% 0%, rgba(93, 125, 240, 0.12), transparent 42%),
    linear-gradient(135deg, rgba(39, 48, 68, 0.99), rgba(25, 32, 47, 0.99));
}

.sky-map-search-results--light {
  background:
    radial-gradient(circle at 10% 0%, rgba(202, 226, 255, 0.42), transparent 44%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.99), rgba(244, 247, 252, 0.99));
  border-color: rgba(132, 143, 160, 0.22);
  box-shadow: 0 22px 56px rgba(35, 42, 58, 0.20);
}

.sky-map-search-result {
  display: block;
  width: 100%;
  padding: 12px 16px;
  color: var(--astro-text);
  background: transparent;
  border: 0;
  border-bottom: 1px solid rgba(132, 143, 160, 0.14);
  text-align: left;
  cursor: pointer;
  transition: background 0.2s ease;
}

.sky-map-search-result:last-child {
  border-bottom: 0;
}

.sky-map-search-results--dark .sky-map-search-result {
  border-bottom-color: rgba(190, 202, 232, 0.12);
}

.sky-map-search-results--dark .sky-map-search-result:hover,
.sky-map-search-results--dark .sky-map-search-result:focus-visible {
  background: rgba(93, 125, 240, 0.14);
}

.sky-map-search-results--light .sky-map-search-result {
  border-bottom-color: rgba(132, 143, 160, 0.16);
}

.sky-map-search-results--light .sky-map-search-result:hover,
.sky-map-search-results--light .sky-map-search-result:focus-visible {
  background: rgba(74, 116, 223, 0.10);
}

.sky-map-search-result-title,
.sky-map-search-result-details {
  display: block;
}

.sky-map-search-result-title {
  color: var(--astro-text);
  font-size: 1rem;
  font-weight: 500;
  line-height: 1.35;
}

.sky-map-search-result-details {
  margin-top: 4px;
  color: var(--astro-muted);
  font-size: 0.75rem;
  line-height: 1.35;
}

.sky-map-search-state {
  display: flex;
  min-height: 160px;
  align-items: center;
  justify-content: center;
  padding: 24px 16px;
  color: var(--astro-muted);
  font-size: 1rem;
  text-align: center;
}

.sky-map-coordinate-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
}

.sky-map-field-size {
  flex: 0 0 auto;
  white-space: nowrap;
}

.sky-map-image-card {
  color: var(--astro-text) !important;
  border: 1px solid var(--astro-card-border) !important;
  border-radius: 14px !important;
  overflow: hidden;
}

.sky-map-image-card--dark {
  background:
    radial-gradient(circle at 10% 0%, rgba(93, 125, 240, 0.12), transparent 42%),
    linear-gradient(135deg, rgba(39, 48, 68, 0.99), rgba(25, 32, 47, 0.99)) !important;
  box-shadow: 0 22px 60px rgba(0, 0, 0, 0.38) !important;
}

.sky-map-image-card--light {
  background:
    radial-gradient(circle at 10% 0%, rgba(202, 226, 255, 0.42), transparent 44%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.99), rgba(244, 247, 252, 0.99)) !important;
  box-shadow: 0 22px 56px rgba(35, 42, 58, 0.20) !important;
}

.sky-map-image-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 18px !important;
  color: var(--astro-text);
  font-size: 1rem;
  white-space: normal;
}

.sky-map-image-content {
  position: relative;
  min-height: 420px;
  padding: 0 !important;
  background: #05070c;
}

.sky-map-object-image {
  display: block;
  width: 100%;
  max-height: 70vh;
  object-fit: contain;
}

.sky-map-image-state {
  display: flex;
  min-height: 420px;
  align-items: center;
  justify-content: center;
  padding: 24px;
  color: var(--astro-muted);
  text-align: center;
}

.sky-map-image-footer {
  display: flex !important;
  min-height: 48px;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 8px 14px 10px 18px !important;
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.sky-map-image-credit {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sky-map-image-nav {
  display: inline-flex;
  flex: 0 0 auto;
  align-items: center;
  gap: 6px;
}

.sky-map-image-nav-count {
  min-width: 42px;
  color: var(--astro-text);
  font-size: 0.875rem;
  font-weight: 600;
  text-align: center;
  white-space: nowrap;
}

@media (max-width: 600px) {
  .sky-map-page {
    height: calc(100dvh - 64px);
    min-height: 420px;
  }

  .sky-map-info {
    right: 8px;
    top: 76px;
    width: calc(100% - 16px);
    padding: 12px;
  }

  .sky-map-search-panel {
    top: 8px;
    left: 72px;
    width: calc(100% - 80px);
    transform: none;
  }

  .sky-map-coordinate-row {
    flex-wrap: wrap;
    gap: 4px 12px;
  }

  .sky-map-image-footer {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .sky-map-image-credit {
    width: 100%;
    white-space: normal;
  }
}

@media (min-width: 601px) and (max-width: 1200px) {
  .sky-map-search-panel {
    left: 50%;
  }

  .sky-map-info {
    top: 82px;
  }
}
</style>
