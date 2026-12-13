<template>
  <v-container
    fluid
    class="fits-viewer-view session-detail-view"
    :class="`fits-viewer-view--${themeStore.activeTheme}`"
  >
    <v-card class="session-detail-card">
      <v-card-title class="text-h5 d-flex justify-space-between align-center">
        <span>{{ t('fits.title') }}</span>
      <v-chip v-if="summary" color="primary" variant="tonal" size="small">
        {{ summary.file_id }}
      </v-chip>
      </v-card-title>
      <v-card-subtitle>
        {{ t('fits.subtitle') }}
      </v-card-subtitle>
      <v-divider></v-divider>
      <v-card-text>

    <v-sheet class="fits-panel">
      <div class="fits-toolbar">
        <v-text-field
          v-model="fitsPath"
          :label="t('fits.filePath')"
          density="compact"
          variant="outlined"
          hide-details
          @keyup.enter="importFits"
        />
        <v-btn
          variant="tonal"
          prepend-icon="mdi-folder-open-outline"
          :loading="selectingFitsFile"
          @click="selectFitsFile"
        >
          {{ t('fits.browse') }}
        </v-btn>
        <v-btn
          color="primary"
          prepend-icon="mdi-file-eye-outline"
          :loading="loading"
          :disabled="!fitsPath.trim()"
          @click="importFits"
        >
          {{ t('fits.open') }}
        </v-btn>
      </div>
    </v-sheet>

    <div v-if="summary" class="fits-workspace mt-4">
      <div class="fits-workspace-preview">
        <v-sheet class="fits-panel fits-preview-panel">
          <div class="fits-panel-title">
            <span>{{ t('fits.preview') }}</span>
          </div>

          <div class="fits-preview-frame main-photo-column">
            <div
              v-if="previewSource"
              v-show="!aberrationInspectorActive"
              ref="previewScrollRef"
              class="fits-preview-scroll"
              :class="{
                'fits-preview-scroll--dragging': isPanning,
                'fits-preview-scroll--pan': previewTool === 'pan',
                'fits-preview-scroll--zoom': previewTool === 'zoom',
                'fits-preview-scroll--zoom-out': previewTool === 'zoom' && previewZoomsOut,
                'fits-preview-scroll--pointer': previewTool === 'pointer'
              }"
              @click="handlePreviewClick"
              @pointerdown="handlePreviewPointerDown"
              @pointermove="handlePreviewPointerMove"
              @pointerup="endPan"
              @pointercancel="endPan"
              @pointerleave="handlePreviewPointerLeave"
              @scroll.passive="updatePreviewViewportOverlay"
            >
              <div
                class="fits-preview-stage main-photo-wrapper"
                :class="{ 'fits-preview-stage--fit': zoomPreset === 'fit' }"
              >
                <canvas
                  ref="previewCanvasRef"
                  :width="previewNaturalWidth"
                  :height="previewNaturalHeight"
                  role="img"
                  :aria-label="t('fits.previewAria')"
                  class="fits-preview-image main-photo-img"
                  :class="{ 'fits-preview-image--fit': zoomPreset === 'fit' }"
                  :style="previewImageStyle"
                />
              </div>
              <svg
                v-if="tiltVisible && tiltAnalysis && previewSource"
                class="fits-tilt-overlay"
                :style="imageOverlayStyle"
                :viewBox="`0 0 ${previewNaturalWidth} ${previewNaturalHeight}`"
                preserveAspectRatio="none"
                role="img"
                :aria-label="tiltOverlayAriaLabel"
              >
                <defs>
                  <marker id="fits-tilt-arrowhead" markerWidth="40" markerHeight="20" refX="0" refY="10" orient="auto" markerUnits="userSpaceOnUse">
                    <path class="fits-tilt-overlay-arrowhead" d="M 0 0 L 40 10 L 0 20 z" />
                  </marker>
                </defs>
                <rect
                  class="fits-tilt-overlay-frame"
                  :x="tiltOverlayDrawing.marginX"
                  :y="tiltOverlayDrawing.marginY"
                  :width="tiltOverlayDrawing.frameWidth"
                  :height="tiltOverlayDrawing.frameHeight"
                />
                <line
                  class="fits-tilt-overlay-line"
                  :x1="tiltOverlayDrawing.marginX"
                  :y1="tiltOverlayDrawing.marginY"
                  :x2="tiltOverlayDrawing.width - tiltOverlayDrawing.marginX"
                  :y2="tiltOverlayDrawing.height - tiltOverlayDrawing.marginY"
                />
                <line
                  class="fits-tilt-overlay-line"
                  :x1="tiltOverlayDrawing.width - tiltOverlayDrawing.marginX"
                  :y1="tiltOverlayDrawing.marginY"
                  :x2="tiltOverlayDrawing.marginX"
                  :y2="tiltOverlayDrawing.height - tiltOverlayDrawing.marginY"
                />
                <line
                  v-if="tiltOverlayDrawing.arrow"
                  class="fits-tilt-overlay-arrow"
                  :x1="tiltOverlayDrawing.arrow.x1"
                  :y1="tiltOverlayDrawing.arrow.y1"
                  :x2="tiltOverlayDrawing.arrow.x2"
                  :y2="tiltOverlayDrawing.arrow.y2"
                  marker-end="url(#fits-tilt-arrowhead)"
                />
                <g
                  v-for="label in tiltOverlayDrawing.labels"
                  :key="label.key"
                  class="fits-tilt-overlay-label"
                  :class="{ 'fits-tilt-overlay-label--high': label.key === tiltAnalysis.tilt.high_side }"
                >
                  <text
                    :x="label.textX"
                    :y="label.textY"
                    :text-anchor="label.anchor"
                    :style="{ fontSize: `${tiltOverlayDrawing.labelFont}px` }"
                  >
                    {{ label.value }}
                  </text>
                </g>
                <g class="fits-tilt-overlay-center">
                  <text
                    :x="tiltOverlayDrawing.centerX + tiltOverlayDrawing.centerFont * 0.2"
                    :y="tiltOverlayDrawing.centerY + tiltOverlayDrawing.centerFont * 1.15"
                    text-anchor="start"
                    :style="{ fontSize: `${tiltOverlayDrawing.centerFont}px` }"
                  >
                    {{ formatTiltLabel(tiltAnalysis.zones.center.fwhm_px) }}
                  </text>
                </g>
              </svg>
              <svg
                v-if="starsVisible && starDetection && previewSource"
                class="fits-stars-overlay"
                :style="imageOverlayStyle"
                :viewBox="`0 0 ${previewNaturalWidth} ${previewNaturalHeight}`"
                preserveAspectRatio="none"
                role="img"
                :aria-label="t('fits.starsOverlayAria', { count: starDetection.stars_count })"
              >
                <g v-for="(star, index) in starOverlayDrawing" :key="index">
                  <circle :cx="star.x" :cy="star.y" :r="star.radius" />
                  <text
                    v-if="star.label"
                    :x="star.x"
                    :y="star.labelY"
                    text-anchor="middle"
                    :style="{ fontSize: `${starOverlayFontSize}px` }"
                  >{{ star.label }}</text>
                </g>
              </svg>
              <div
                v-if="previewTool === 'pointer' && hoverPixel"
                class="fits-preview-pixel-tooltip"
                :style="hoverPixelTooltipStyle"
              >
                <template v-if="hoverPixelChannels.length > 1">
                  <div class="fits-preview-pixel-tooltip-grid">
                    <span class="fits-preview-pixel-tooltip-coordinates">
                      {{ t('fits.coordinateX') }} {{ hoverPixel.x }} {{ t('fits.coordinateY') }} {{ hoverPixel.y }}
                    </span>
                    <span>{{ hoverPixelChannels[0].label }}</span>
                    <span>{{ hoverPixelChannels[0].value }}</span>
                    <template
                      v-for="channel in hoverPixelChannels.slice(1)"
                      :key="channel.label"
                    >
                      <span aria-hidden="true"></span>
                      <span>{{ channel.label }}</span>
                      <span>{{ channel.value }}</span>
                    </template>
                  </div>
                </template>
                <template v-else>
                  {{ t('fits.coordinateX') }} {{ hoverPixel.x }} {{ t('fits.coordinateY') }} {{ hoverPixel.y }} {{ formatPixelValue(hoverPixel) }}
                </template>
              </div>
            </div>
            <div v-if="aberrationInspectorActive && inspectorSource" class="fits-inspector-view">
              <canvas
                ref="inspectorCanvasRef"
                :width="inspectorSource.width"
                :height="inspectorSource.height"
                role="img"
                :aria-label="t('fits.aberrationInspectorAria')"
                class="fits-inspector-image"
              />
            </div>
            <div v-if="!aberrationInspectorActive && showPreviewMinimap" class="fits-preview-minimap" aria-hidden="true">
              <canvas
                ref="previewMinimapCanvasRef"
                class="fits-preview-minimap-image"
                :width="previewMinimapDimensions.width"
                :height="previewMinimapDimensions.height"
              />
              <div class="fits-preview-minimap-viewport" :style="previewMinimapViewportStyle" />
            </div>
            <v-progress-circular v-if="previewLoading || inspectorLoading" class="fits-preview-loading" indeterminate />
            <div v-if="!previewSource && !previewLoading" class="fits-empty">{{ t('fits.noPreview') }}</div>
          </div>

          <div class="fits-panel-title">
            <span>{{ t('fits.histogram') }}</span>
            <div class="fits-histogram-actions">
              <Switch
                v-model="linkedStretch"
                class="fits-linked-stretch-control"
                :label="t('fits.linkedStretch')"
                color="primary"
                hide-details
                :disabled="!canUnlinkStretch"
              />
              <v-btn-toggle
                v-if="canUnlinkStretch"
                v-model="activeHistogramChannel"
                class="fits-channel-toggle"
                density="compact"
                variant="outlined"
                mandatory
                :disabled="linkedStretch"
              >
                <v-btn
                  v-for="channel in histogramChannels"
                  :key="channel.key"
                  class="fits-channel-toggle-btn"
                  :class="`fits-channel-toggle-btn--${channel.key}`"
                  :value="channel.key"
                  size="small"
                  :aria-label="t('fits.channelStretch', { channel: channelLabel(channel) })"
                >
                  {{ channelShortLabel(channel) }}
                </v-btn>
              </v-btn-toggle>
              <v-btn
                class="fits-histogram-zoom-btn"
                size="small"
                variant="tonal"
                :disabled="histogramZoom >= maxHistogramZoom"
                @click="zoomHistogramIn"
              >
                <v-icon icon="mdi-plus" />
              </v-btn>
              <v-btn
                class="fits-histogram-zoom-btn"
                size="small"
                variant="tonal"
                :disabled="histogramZoom <= 1"
                @click="zoomHistogramOut"
              >
                <v-icon icon="mdi-minus" />
              </v-btn>
              <v-tooltip location="top">
                <template #activator="{ props: tooltipProps }">
                  <v-btn
                    v-bind="tooltipProps"
                    class="fits-histogram-zoom-btn"
                    size="small"
                    variant="tonal"
                    :color="autoWhiteBalanceSnapshot ? 'primary' : undefined"
                    :aria-label="t(autoWhiteBalanceSnapshot ? 'fits.resetAutoWhiteBalance' : 'fits.autoWhiteBalance')"
                    :aria-pressed="Boolean(autoWhiteBalanceSnapshot)"
                    @click="applyMedianAutoWhiteBalance"
                  >
                    <v-icon icon="mdi-alpha-a-box-outline" />
                  </v-btn>
                </template>
                <span>{{ t(autoWhiteBalanceSnapshot ? 'fits.resetAutoWhiteBalance' : 'fits.autoWhiteBalance') }}</span>
              </v-tooltip>
              <v-btn size="small" variant="tonal" :disabled="histogramZoom <= 1" @click="resetHistogramZoom">
                {{ t('fits.resetZoom') }}
              </v-btn>
              <v-btn size="small" variant="tonal" prepend-icon="mdi-restore" @click="resetStretch">
                {{ t('fits.resetStretch') }}
              </v-btn>
            </div>
          </div>
          <div
            v-if="histogram.counts.length"
            class="fits-histogram"
            :class="{
              'fits-histogram--inverted': stretch.invert,
              'fits-histogram--rgb': usesChannelStretch
            }"
          >
            <div
              class="fits-histogram-window"
              :class="histogramWindowClasses"
              :style="histogramWindowStyle"
            />
            <template v-if="usesChannelStretch">
              <svg
                v-for="series in histogramRgbSeries"
                :key="series.key"
                class="fits-histogram-curve fits-histogram-curve--channel"
                :class="[
                  `fits-histogram-curve--${series.key}`,
                  { 'fits-histogram-curve--active': series.key === activeHistogramChannel }
                ]"
                viewBox="0 0 100 100"
                preserveAspectRatio="none"
                aria-hidden="true"
              >
                <path class="fits-histogram-area" :d="series.areaPath" />
                <path class="fits-histogram-line" :d="series.linePath" />
              </svg>
            </template>
            <template v-else>
              <svg
                class="fits-histogram-curve fits-histogram-curve--mono"
                viewBox="0 0 100 100"
                preserveAspectRatio="none"
                aria-hidden="true"
              >
                <path class="fits-histogram-area" :d="histogramCurve.areaPath" />
                <path class="fits-histogram-line" :d="histogramCurve.linePath" />
              </svg>
            </template>
            <div
              v-for="marker in histogramMarkers"
              :key="marker.key"
              class="fits-histogram-marker"
              :class="marker.classes"
              :style="histogramMarkerStyle(marker.position)"
            />
          </div>
          <div v-if="histogram.counts.length" class="fits-histogram-axis">
            <span
              v-for="tick in histogramTicks"
              :key="tick.value"
              :style="{ left: `${tick.position}%` }"
            >
              {{ tick.label }}
            </span>
          </div>
          <div
            v-if="histogram.counts.length"
            ref="histogramControlRef"
            class="fits-histogram-controls"
            @pointermove="moveHistogramHandle"
            @pointerup="endHistogramHandle"
            @pointercancel="endHistogramHandle"
          >
            <v-tooltip
              v-for="handle in histogramHandles"
              :key="handle.kind"
              location="top"
            >
              <template #activator="{ props: tooltipProps }">
                <button
                  v-bind="tooltipProps"
                  type="button"
                  class="fits-histogram-handle"
                  :class="handle.classes"
                  :style="{ left: `${handle.position}%` }"
                  :aria-label="handle.label"
                  @pointerdown.stop.prevent="startHistogramHandle($event, handle.kind)"
                />
              </template>
              <span>{{ handle.label }}</span>
            </v-tooltip>
          </div>
          <div v-else class="fits-empty">{{ t('fits.noHistogram') }}</div>
        </v-sheet>
      </div>

      <div class="fits-workspace-sidebar">
        <v-sheet class="fits-panel">
          <div class="fits-panel-title">{{ t('fits.summary') }}</div>
          <div class="fits-kv-list">
            <div v-for="item in summaryItems" :key="item.label" class="fits-kv-row">
              <span>{{ item.label }}</span>
              <strong>{{ item.value }}</strong>
            </div>
          </div>
        </v-sheet>

        <v-sheet class="fits-panel fits-preview-controls-panel mt-4">
          <div class="fits-controls">
            <Select
              v-model="selectedHdu"
              :items="hduItems"
              :label="t('fits.hdu')"
              density="compact"
              @update:model-value="loadHduData"
            />
            <Select
              v-model="stretch.mode"
              :items="stretchModeItems"
              :label="t('fits.mode')"
              density="compact"
              @update:model-value="queuePreviewRender"
            />
            <div class="fits-preview-toggle-row">
              <Switch
                v-model="stretch.invert"
                class="fits-invert-control"
                :label="t('fits.invert')"
                color="primary"
                hide-details
                @update:model-value="queuePreviewRender"
              />
              <v-btn-toggle v-model="zoomPreset" class="fits-zoom-preset-toggle" density="compact" variant="outlined">
                <v-btn value="fit" size="small" @click="setFitZoom">
                  {{ t('fits.fitView') }}
                </v-btn>
              </v-btn-toggle>
              <v-btn-toggle v-model="previewTool" class="fits-preview-tool-toggle" density="compact" variant="outlined">
                <v-btn value="pan" size="small" icon="mdi-hand-back-right-outline" />
                <v-btn value="zoom" size="small" icon="mdi-magnify" />
                <v-btn value="pointer" size="small" icon="mdi-cursor-default-outline" />
              </v-btn-toggle>
            </div>
          </div>

          <div class="fits-zoom-controls">
            <Slider
              v-model="previewZoom"
              :label="t('fits.zoom')"
              min="0.25"
              max="4"
              step="0.05"
              thumb-label
              density="compact"
              hide-details
              @update:model-value="setPreviewZoom"
            />
            <div class="fits-zoom-value">{{ Math.round(previewZoom * 100) }}%</div>
          </div>
          <div class="fits-preview-actions">
            <v-chip size="small" variant="tonal" :color="imageType === 'bayer' || imageType === 'rgb' ? 'success' : 'grey'">
              {{ t(imageTypeLabelKey) }}
            </v-chip>
            <Switch
              v-model="debayerPreview"
              :label="t('fits.debayer')"
              color="primary"
              hide-details
              :disabled="!isBayerRaw"
              @update:model-value="() => loadPreview()"
            />
            <v-btn size="small" variant="tonal" prepend-icon="mdi-refresh" @click="() => loadPreview({ force: true })">
              {{ t('fits.refresh') }}
            </v-btn>
          </div>
        </v-sheet>

        <v-sheet class="fits-panel fits-tilt-panel mt-4">
          <div class="fits-analysis-actions">
            <v-tooltip location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  class="fits-histogram-zoom-btn"
                  size="small"
                  variant="tonal"
                  :color="tiltVisible ? 'primary' : undefined"
                  :aria-label="t(tiltVisible ? 'fits.hideTilt' : 'fits.showTilt')"
                  :aria-pressed="tiltVisible"
                  :loading="tiltLoading"
                  :disabled="!summary || selectedHdu == null"
                  @click="toggleTilt"
                >
                  <v-icon icon="mdi-texture-box" />
                </v-btn>
              </template>
              <span>{{ t(tiltVisible ? 'fits.hideTilt' : 'fits.showTilt') }}</span>
            </v-tooltip>
            <v-tooltip location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  class="fits-histogram-zoom-btn"
                  size="small"
                  variant="tonal"
                  :color="starsVisible ? 'primary' : undefined"
                  :aria-label="t(starsVisible ? 'fits.hideStars' : 'fits.showStars')"
                  :aria-pressed="starsVisible"
                  :loading="starsLoading"
                  :disabled="!summary || selectedHdu == null"
                  @click="toggleStars"
                >
                  <v-icon icon="mdi-star-check-outline" />
                </v-btn>
              </template>
              <span>{{ t(starsVisible ? 'fits.hideStars' : 'fits.showStars') }}</span>
            </v-tooltip>
            <v-tooltip location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  class="fits-histogram-zoom-btn"
                  size="small"
                  variant="tonal"
                  :color="aberrationInspectorActive ? 'primary' : undefined"
                  :aria-label="t('fits.aberrationInspector')"
                  :aria-pressed="aberrationInspectorActive"
                  :loading="inspectorLoading"
                  :disabled="!summary || selectedHdu == null"
                  @click="toggleAberrationInspector"
                >
                  <v-icon icon="mdi-image-search-outline" />
                </v-btn>
              </template>
              <span>{{ t('fits.aberrationInspector') }}</span>
            </v-tooltip>
            <v-btn
              size="small"
              variant="tonal"
              prepend-icon="mdi-download"
              :loading="previewPngSaving"
              :disabled="!summary || !previewSource || previewLoading || previewPngSaving || previewSessionSaving"
              @click="savePreviewPng"
            >
              {{ t('fits.savePreviewPng') }}
            </v-btn>
            <v-btn
              size="small"
              variant="tonal"
              prepend-icon="mdi-image-plus-outline"
              :loading="previewSessionsLoading || previewSessionSaving"
              :disabled="!summary || !previewSource || previewLoading || previewPngSaving || previewSessionsLoading || previewSessionSaving"
              @click="openSavePreviewToSession"
            >
              {{ t('fits.addPngToSession') }}
            </v-btn>
          </div>
          <v-expand-transition>
            <div v-if="savePreviewToSessionPickerVisible" class="fits-session-picker-row">
              <Select
                v-model="selectedPreviewSessionId"
                :items="previewSessionOptions"
                item-title="displayName"
                item-value="id"
                :label="t('fits.selectSessionForPng')"
                :menu-props="{
                  attach: false,
                  contentClass: 'fits-session-picker-menu',
                  maxHeight: 310
                }"
                :loading="previewSessionsLoading"
                :disabled="previewSessionsLoading || previewSessionSaving || !previewSessionOptions.length"
                :no-data-text="t('fits.noSessionsForPng')"
                clearable
                density="compact"
                hide-details
              />
              <div class="fits-session-picker-actions">
                <v-btn
                  variant="text"
                  :disabled="previewSessionSaving"
                  @click="closeSavePreviewToSessionPicker"
                >
                  {{ t('common.cancel') }}
                </v-btn>
                <v-btn
                  color="primary"
                  variant="tonal"
                  :loading="previewSessionSaving"
                  :disabled="!selectedPreviewSessionId || previewSessionsLoading || previewSessionSaving"
                  @click="savePreviewToSession"
                >
                  {{ t('fits.addPngToSession') }}
                </v-btn>
              </div>
            </div>
          </v-expand-transition>
          <div v-if="starsVisible && starDetection" class="fits-stars-summary">
            {{ t('fits.starsSummary', {
              count: starDetection.stars_count,
              fwhm: formatTiltFwhm(starDetection.median_fwhm_px)
            }) }}
          </div>
          <div v-if="tiltVisible && tiltAnalysis" class="fits-tilt-results">
            <div class="fits-tilt-summary">
              {{ t('fits.tiltSpreadSummary', {
                spread: tiltAnalysis.tilt.spread_px.toFixed(2),
                percent: tiltAnalysis.tilt.spread_percent.toFixed(1),
                side: tiltAnalysis.tilt.high_side
                  ? t(`fits.tiltSides.${tiltAnalysis.tilt.high_side}`)
                  : t('fits.tiltNoGradient')
              }) }}
            </div>
            <div class="fits-tilt-matrix">
              <div
                v-for="zone in tiltZoneItems"
                :key="zone.key"
                class="fits-tilt-zone"
              >
                <span>{{ t(`fits.tiltZones.${zone.key}`) }}</span>
                <strong>{{ zone.value }}</strong>
                <small>{{ t('fits.tiltStarCount', { count: zone.stars }) }}</small>
              </div>
            </div>
            <div class="fits-tilt-center">
              {{ t('fits.tiltCenter', {
                value: formatTiltFwhm(tiltAnalysis.zones.center.fwhm_px),
                stars: tiltAnalysis.zones.center.stars
              }) }}
            </div>
            <div class="fits-viewer-muted fits-tilt-footnote">{{ t('fits.tiltMetricNote') }}</div>
          </div>
        </v-sheet>
      </div>
    </div>
      </v-card-text>
    </v-card>

  </v-container>
</template>

<script setup>
import { computed, inject, markRaw, nextTick, onActivated, onBeforeUnmount, onDeactivated, ref, watch } from 'vue'
import axios from 'axios'
import { useI18n } from 'vue-i18n'
import Select from '../components/elements/Select.vue'
import Slider from '../components/elements/Slider.vue'
import Switch from '../components/elements/Switch.vue'
import { useSessionStore } from '../stores/sessionStore'
import { useThemeStore } from '../stores/themeStore'

defineOptions({ name: 'FitsViewerView' })

const FITS_FILE_PATH = ''
const themeStore = useThemeStore()
const sessionStore = useSessionStore()
const { t } = useI18n()
const showToast = inject('showToast')

const fitsPath = ref(FITS_FILE_PATH)
const loading = ref(false)
const selectingFitsFile = ref(false)
const previewLoading = ref(false)
const previewPngSaving = ref(false)
const previewSessionSaving = ref(false)
const previewSessionsLoading = ref(false)
const savePreviewToSessionPickerVisible = ref(false)
const selectedPreviewSessionId = ref(null)
const previewSessionOptions = ref([])
const pixelLoading = ref(false)
const summary = ref(null)
const tiltAnalysis = ref(null)
const tiltVisible = ref(false)
const tiltLoading = ref(false)
const starDetection = ref(null)
const starsVisible = ref(false)
const starsLoading = ref(false)
const aberrationInspectorActive = ref(false)
const inspectorSource = ref(null)
const inspectorLoading = ref(false)
const selectedHdu = ref(null)
const headerCards = ref([])
const histogram = ref({ counts: [], edges: [] })
const previewSource = ref(null)
const pixelX = ref(10)
const pixelY = ref(10)
const pixel = ref(null)
const previewZoom = ref(1)
const zoomPreset = ref('fit')
const previewTool = ref('pan')
const previewZoomsOut = ref(false)
const debayerPreview = ref(false)
const linkedStretch = ref(true)
const activeHistogramChannel = ref('red')
const previewMaxSize = ref(1024)
const centerAfterPreviewLoad = ref(false)
const hoverPixel = ref(null)
const hoverPixelPosition = ref({ x: 0, y: 0 })
const hoverPixelPlacement = ref('right')
const hoverPixelRequest = ref({
  key: '',
  lastAt: 0,
  sequence: 0
})
const previewZoomAnchor = ref(null)
const previewNaturalWidth = ref(0)
const previewNaturalHeight = ref(0)
const previewScrollRef = ref(null)
const previewCanvasRef = ref(null)
const inspectorCanvasRef = ref(null)
const previewMinimapCanvasRef = ref(null)
const previewFitsViewport = ref(false)
const previewViewportBox = ref({
  left: 0,
  top: 0,
  width: 0,
  height: 0,
  imageWidth: 0,
  imageHeight: 0
})
const imageOverlayBox = ref({ left: 0, top: 0, width: 0, height: 0 })
const histogramControlRef = ref(null)
const histogramZoom = ref(1)
const channelHistograms = ref([])
const autoWhiteBalanceSnapshot = ref(null)
const isPanning = ref(false)
const panState = ref({
  pointerId: null,
  startX: 0,
  startY: 0,
  scrollLeft: 0,
  scrollTop: 0
})
const histogramDrag = ref({
  pointerId: null,
  kind: null
})
const histogramDragRange = ref(null)
const maxHistogramZoom = 32
const histogramDisplayBins = 512
const fitPreviewMaxSize = 1024
const previewSourceCacheByteLimit = 128 * 1024 * 1024
const previewSourceCache = new Map()
let previewRequestController = null
let previewRequestSequence = 0
let previewRenderFrame = null
let inspectorRequestController = null
let inspectorRequestSequence = 0

const defaultStretchPercentiles = {
  black: 0.005,
  white: 0.995
}

const defaultStretch = {
  black: 0,
  white: 1,
  midtone: 0.5,
  mode: 'asinh',
  invert: false
}

const fitsErrorTranslationKeys = {
  'Unable to open the system dialog': 'fits.systemDialogOpenError',
  'Unable to open the system folder dialog': 'fits.systemDialogOpenError',
  'No supported system file dialog is available': 'fits.systemFileDialogUnavailable',
  'Selected path is not a file': 'fits.selectedPathNotFile',
  'Image is too small for tilt analysis.': 'fits.tiltErrors.imageTooSmall',
  'Not enough valid image pixels for tilt analysis.': 'fits.tiltErrors.invalidPixels',
  'Image is too small for star detection.': 'fits.starImageTooSmall',
  'Not enough valid image pixels for star detection.': 'fits.starInvalidPixels',
  'No stars were detected. Check focus and image signal.': 'fits.tiltErrors.noStars',
  'Too few usable stars were detected for a reliable tilt estimate.': 'fits.tiltErrors.tooFewStars',
  'Not enough stars in the corner regions to estimate sensor tilt.': 'fits.tiltErrors.corners'
}

const tiltZoneItems = computed(() => {
  if (!tiltAnalysis.value) return []
  return ['top_left', 'top_right', 'bottom_left', 'bottom_right'].map((key) => ({
    key,
    value: formatTiltFwhm(tiltAnalysis.value.zones[key].fwhm_px),
    stars: tiltAnalysis.value.zones[key].stars
  }))
})

const imageOverlayStyle = computed(() => ({
  left: `${imageOverlayBox.value.left}px`,
  top: `${imageOverlayBox.value.top}px`,
  width: `${imageOverlayBox.value.width}px`,
  height: `${imageOverlayBox.value.height}px`
}))

const starOverlayFontSize = computed(() => Math.max(9, previewNaturalWidth.value * 0.011))
const starOverlayDrawing = computed(() => {
  const detection = starDetection.value
  const stars = detection?.stars
  if (!Array.isArray(stars) || !previewNaturalWidth.value || !previewNaturalHeight.value) return []
  const scaleX = previewNaturalWidth.value / detection.width
  const scaleY = previewNaturalHeight.value / detection.height
  const minRadius = previewNaturalWidth.value * 0.006
  const labelStep = Math.max(1, Math.ceil(stars.length / 250))
  return stars.map((star, index) => {
    const x = star.x * scaleX
    const y = star.y * scaleY
    const radius = Math.max(minRadius, star.fwhm_px * Math.min(scaleX, scaleY) * 1.5)
    return {
      x,
      y,
      radius,
      labelY: y - radius - starOverlayFontSize.value * 0.3 < starOverlayFontSize.value
        ? y + radius + starOverlayFontSize.value
        : y - radius - starOverlayFontSize.value * 0.3,
      label: index % labelStep === 0 ? star.fwhm_px.toFixed(2) : null
    }
  })
})

const tiltOverlayDrawing = computed(() => {
  const width = previewNaturalWidth.value
  const height = previewNaturalHeight.value
  const frameSide = Math.min(width, height) * 0.5
  const marginX = (width - frameSide) / 2
  const marginY = (height - frameSide) / 2
  const fontSize = height * 0.019
  const labelGapX = width * 0.006
  const labelGapY = height * 0.006
  const labelPositions = {
    top_left: { x: marginX - labelGapX, y: marginY - labelGapY, anchor: 'end' },
    top_right: { x: width - marginX + labelGapX, y: marginY - labelGapY, anchor: 'start' },
    bottom_left: { x: marginX - labelGapX, y: height - marginY + labelGapY + fontSize, anchor: 'end' },
    bottom_right: { x: width - marginX + labelGapX, y: height - marginY + labelGapY + fontSize, anchor: 'start' }
  }
  const labels = tiltAnalysis.value
    ? Object.entries(labelPositions).map(([key, position]) => ({
      key,
      textX: position.x,
      textY: position.y,
      anchor: position.anchor,
      value: formatTiltLabel(tiltAnalysis.value.zones[key].fwhm_px)
    }))
    : []

  let arrow = null
  const tilt = tiltAnalysis.value?.tilt
  const slopeLength = tilt ? Math.hypot(tilt.slope_x, tilt.slope_y) : 0
  if (tilt && tilt.spread_px >= 0.03 && slopeLength > 0) {
    const arrowLength = Math.min(width, height) * 0.135
    arrow = {
      x1: width / 2,
      y1: height / 2,
      x2: width / 2 + (tilt.slope_x / slopeLength) * arrowLength,
      y2: height / 2 + (tilt.slope_y / slopeLength) * arrowLength
    }
  }

  return {
    width,
    height,
    marginX,
    marginY,
    frameWidth: frameSide,
    frameHeight: frameSide,
    labels,
    arrow,
    centerX: width / 2,
    centerY: height / 2,
    centerFont: fontSize,
    labelFont: fontSize
  }
})

const tiltOverlayAriaLabel = computed(() => {
  if (!tiltAnalysis.value) return t('fits.tiltOverlayAria')
  const side = tiltAnalysis.value.tilt.high_side
    ? t(`fits.tiltSides.${tiltAnalysis.value.tilt.high_side}`)
    : t('fits.tiltNoGradient')
  return t('fits.tiltOverlayAriaWithSide', { side })
})

const histogramChannels = [
  { key: 'red', shortLabelKey: 'fits.channelShort.red', labelKey: 'fits.channels.red', index: 0 },
  { key: 'green', shortLabelKey: 'fits.channelShort.green', labelKey: 'fits.channels.green', index: 1 },
  { key: 'blue', shortLabelKey: 'fits.channelShort.blue', labelKey: 'fits.channels.blue', index: 2 }
]

const stretch = ref({ ...defaultStretch })
const channelStretch = ref(createChannelStretch(defaultStretch))
const channelStretchDeltas = ref(createChannelStretchDeltas())
const channelWhiteBalanceOffsets = ref(createChannelWhiteBalanceOffsets())

const stretchModes = ['linear', 'log', 'asinh']
const stretchModeItems = computed(() => stretchModes.map((mode) => ({
  title: t(`fits.stretchModes.${mode}`),
  value: mode
})))

const hduItems = computed(() => {
  if (!summary.value) return []
  return summary.value.hdus.map((hdu) => ({
    title: `${hdu.index}: ${hdu.name || t('fits.hdu')} ${formatShape(hdu.shape)}`,
    value: hdu.index
  }))
})

const selectedHduSummary = computed(() => {
  if (!summary.value) return null
  return summary.value.hdus.find((hdu) => hdu.index === selectedHdu.value) || null
})

const imageType = computed(() => selectedHduSummary.value?.image_type || 'mono')
const imageTypeLabelKey = computed(() => ({
  bayer: 'fits.colorRaw',
  rgb: 'fits.rgb',
  other: 'fits.multiplane',
  mono: 'fits.mono'
})[imageType.value] || 'fits.mono')
const isBayerRaw = computed(() => imageType.value === 'bayer')
const canUnlinkStretch = computed(() => previewSource.value?.channels === 3)
const usesChannelStretch = computed(() => !linkedStretch.value && canUnlinkStretch.value)

const actualPreviewMaxSize = computed(() => {
  const shape = selectedHduSummary.value?.shape
  if (!Array.isArray(shape) || shape.length < 2) return 1024
  const height = Number(shape[shape.length - 2])
  const width = Number(shape[shape.length - 1])
  const largest = Math.max(width, height)
  return Number.isFinite(largest) && largest > 0 ? Math.min(8192, Math.ceil(largest)) : 1024
})

const summaryItems = computed(() => {
  if (!summary.value) return []
  const metadata = summary.value.metadata || {}
  const stats = summary.value.statistics || {}
  const hdu = selectedHduSummary.value
  return [
//    { label: 'Path', value: summary.value.path },
    { label: t('fits.summaryFields.object'), value: metadata.object_name || '—' },
    { label: t('fits.summaryFields.dateObs'), value: metadata.date_obs || '—' },
    { label: t('fits.summaryFields.filter'), value: metadata.filter || '—' },
    { label: t('fits.summaryFields.exposure'), value: metadata.exposure_seconds != null ? `${metadata.exposure_seconds}${t('fits.secondsShort')}` : '—' },
    { label: t('fits.summaryFields.gain'), value: metadata.gain ?? '—' },
    { label: t('fits.summaryFields.offset'), value: metadata.offset ?? '—' },
    { label: t('fits.summaryFields.temperature'), value: metadata.temperature_c != null ? `${metadata.temperature_c} ${t('fits.celsiusShort')}` : '—' },
    { label: t('fits.summaryFields.camera'), value: metadata.camera || '—' },
    { label: t('fits.summaryFields.telescope'), value: metadata.telescope || '—' },
    { label: t('fits.summaryFields.shape'), value: formatShape(hdu?.shape) },
    { label: t('fits.summaryFields.dtype'), value: hdu?.dtype || '—' },
    { label: t('fits.summaryFields.minMax'), value: stats.min != null ? `${stats.min} / ${stats.max}` : '—' },
    { label: t('fits.summaryFields.mean'), value: stats.mean != null ? stats.mean.toFixed(3) : '—' },
    { label: t('fits.summaryFields.median'), value: stats.median != null ? stats.median : '—' },
    { label: t('fits.summaryFields.wcs'), value: summary.value.wcs?.has_wcs ? t('fits.yes') : t('fits.no') }
  ]
})

const histogramCurve = computed(() => {
  return histogramCurveForCounts(histogram.value.counts, histogram.value.edges)
})

const histogramMinValue = computed(() => histogram.value.edges?.[0] ?? 0)
const histogramMaxValue = computed(() => {
  const edges = histogram.value.edges || []
  return edges.length ? edges[edges.length - 1] : 0
})

const histogramCenterValue = computed(() => {
  if (usesChannelStretch.value) {
    const settings = stretchForChannel(activeHistogramChannel.value)
    if (Number.isFinite(settings.black) && Number.isFinite(settings.white) && settings.white > settings.black) {
      return (settings.black + settings.white) / 2
    }
  }

  const blackValue = stretch.value.black
  const whiteValue = stretch.value.white
  if (Number.isFinite(blackValue) && Number.isFinite(whiteValue) && whiteValue > blackValue) {
    return (blackValue + whiteValue) / 2
  }
  return (histogramMinValue.value + histogramMaxValue.value) / 2
})

const histogramVisibleRange = computed(() => {
  const min = histogramMinValue.value
  const max = histogramMaxValue.value
  const fullSpan = max - min
  if (!Number.isFinite(fullSpan) || fullSpan <= 0) return { min, max }

  if (histogramDragRange.value) return histogramDragRange.value

  const span = fullSpan / histogramZoom.value
  const center = Math.min(max - span / 2, Math.max(min + span / 2, histogramCenterValue.value))
  return {
    min: center - span / 2,
    max: center + span / 2
  }
})

const histogramBlackPosition = computed(() => histogramValueToPosition(stretch.value.black))
const histogramWhitePosition = computed(() => histogramValueToPosition(stretch.value.white))
const histogramMidtonePosition = computed(() => {
  const blackValue = stretch.value.black
  const whiteValue = stretch.value.white
  return histogramValueToPosition(blackValue + (whiteValue - blackValue) * stretch.value.midtone)
})

const histogramTicks = computed(() => {
  const min = histogramVisibleRange.value.min
  const max = histogramVisibleRange.value.max
  if (!Number.isFinite(min) || !Number.isFinite(max) || max <= min) return []
  return Array.from({ length: 10 }, (_, index) => {
    const ratio = index / 9
    const value = min + (max - min) * ratio
    return {
      value: index,
      label: String(Math.round(value)),
      position: ratio * 100
    }
  })
})

const histogramWindowStyle = computed(() => {
  if (usesChannelStretch.value) {
    const settings = stretchForChannel(activeHistogramChannel.value)
    const blackPosition = histogramValueToPosition(settings.black)
    const whitePosition = histogramValueToPosition(settings.white)
    return {
      left: histogramPlotLeft(blackPosition),
      width: histogramPlotWidth(Math.max(0, whitePosition - blackPosition))
    }
  }

  return {
    left: histogramPlotLeft(histogramBlackPosition.value),
    width: histogramPlotWidth(Math.max(0, histogramWhitePosition.value - histogramBlackPosition.value))
  }
})

const histogramWindowClasses = computed(() => (
  usesChannelStretch.value ? [`fits-histogram-window--${activeHistogramChannel.value}`] : []
))

const histogramRgbSeries = computed(() => {
  if (!usesChannelStretch.value || channelHistograms.value.length !== histogramChannels.length) return []

  const prepared = channelHistograms.value.map((series) => ({
    ...series,
    visibleCounts: rebinnedHistogramCountsFor(
      series.counts,
      series.edges,
      histogramDisplayOffsetForChannel(series.key)
    )
  }))
  const max = Math.max(...prepared.flatMap((series) => series.visibleCounts), 0)
  if (!max) return []

  const logMax = Math.log1p(max)
  return prepared.map((series) => {
    const curve = histogramCurveForVisibleCounts(series.visibleCounts, logMax)
    return {
      key: series.key,
      areaPath: curve.areaPath,
      linePath: curve.linePath
    }
  })
})

const histogramHandles = computed(() => {
  if (usesChannelStretch.value) {
    const channel = histogramChannels.find((item) => item.key === activeHistogramChannel.value) || histogramChannels[0]
    return channelHistogramHandles(channel)
  }

  return [
    histogramHandle('black', histogramBlackPosition.value, t('fits.handleBlack', { value: Math.round(stretch.value.black), percentile: (histogramValueToPercentile(stretch.value.black) * 100).toFixed(2) }), ['fits-histogram-handle--black'], ['fits-histogram-marker--black']),
    histogramHandle('midtone', histogramMidtonePosition.value, t('fits.handleMidtone', { midtone: stretch.value.midtone.toFixed(2), value: Math.round(histogramPositionToValue(histogramMidtonePosition.value)) }), ['fits-histogram-handle--midtone'], ['fits-histogram-marker--midtone']),
    histogramHandle('white', histogramWhitePosition.value, t('fits.handleWhite', { value: Math.round(stretch.value.white), percentile: (histogramValueToPercentile(stretch.value.white) * 100).toFixed(2) }), ['fits-histogram-handle--white'], ['fits-histogram-marker--white'])
  ]
})

const histogramMarkers = computed(() => histogramHandles.value.map((handle) => ({
  key: `${handle.kind}-marker`,
  position: handle.position,
  classes: handle.markerClasses
})))

const previewImageStyle = computed(() => {
  if (zoomPreset.value === 'fit') return {}
  if (!previewNaturalWidth.value) return {}
  return {
    width: `${previewNaturalWidth.value * previewZoom.value}px`,
    maxWidth: 'none',
    maxHeight: 'none'
  }
})

const previewMinimapDimensions = computed(() => {
  if (!previewNaturalWidth.value || !previewNaturalHeight.value) return { width: 0, height: 0 }
  const scale = Math.min(220 / previewNaturalWidth.value, 150 / previewNaturalHeight.value)
  return {
    width: Math.max(1, Math.round(previewNaturalWidth.value * scale)),
    height: Math.max(1, Math.round(previewNaturalHeight.value * scale))
  }
})

const showPreviewMinimap = computed(() => {
  const box = previewViewportBox.value
  return Boolean(
    previewSource.value &&
    zoomPreset.value !== 'fit' &&
    box.imageWidth &&
    box.imageHeight &&
    (box.width < box.imageWidth - 1 || box.height < box.imageHeight - 1)
  )
})

const previewMinimapViewportStyle = computed(() => {
  const box = previewViewportBox.value
  const minimap = previewMinimapDimensions.value
  if (!box.imageWidth || !box.imageHeight || !minimap.width || !minimap.height) return {}

  return {
    left: `${(box.left / box.imageWidth) * minimap.width}px`,
    top: `${(box.top / box.imageHeight) * minimap.height}px`,
    width: `${Math.max(8, (box.width / box.imageWidth) * minimap.width)}px`,
    height: `${Math.max(8, (box.height / box.imageHeight) * minimap.height)}px`
  }
})

const hoverPixelTooltipStyle = computed(() => ({
  left: `${hoverPixelPosition.value.x}px`,
  top: `${hoverPixelPosition.value.y}px`,
  transform: hoverPixelPlacement.value === 'left'
    ? 'translate(-100%, -50%)'
    : 'translateY(-50%)'
}))

const hoverPixelChannels = computed(() => {
  if (!hoverPixel.value) return []
  const channels = pixelChannelsForDisplay(hoverPixel.value)
  if (channels.length <= 1) return []

  const labels = ['R', 'G', 'B']
  return channels.map((value, index) => ({
    label: labels[index] || String(index + 1),
    value: formatPixelNumber(value)
  }))
})

function preferredPreviewMaxSize() {
  if (zoomPreset.value === 'actual') return actualPreviewMaxSize.value
  return previewSource.value?.maxSize || fitPreviewMaxSize
}

function previewSourceCacheKey(maxSize) {
  return [
    summary.value?.file_id,
    selectedHdu.value,
    debayerPreview.value && isBayerRaw.value ? 'debayered' : 'raw',
    maxSize
  ].join(':')
}

function isPreviewSourceCacheable(source) {
  return source.pixels.byteLength <= previewSourceCacheByteLimit
}

function clearPreviewSources() {
  previewRequestController?.abort()
  previewRequestController = null
  previewRequestSequence += 1
  previewSourceCache.clear()
  previewSource.value = null
  channelHistograms.value = []
  previewNaturalWidth.value = 0
  previewNaturalHeight.value = 0
  previewFitsViewport.value = false
}

function clearInspectorSource() {
  inspectorRequestController?.abort()
  inspectorRequestController = null
  inspectorRequestSequence += 1
  inspectorSource.value = null
  inspectorLoading.value = false
  aberrationInspectorActive.value = false
}

function applyPreviewSource(source) {
  previewSource.value = source
  previewMaxSize.value = source.maxSize
  previewNaturalWidth.value = source.width
  previewNaturalHeight.value = source.height
  previewFitsViewport.value = false
  rebuildChannelHistograms(source)
  nextTick(() => {
    queuePreviewRender()
    updatePreviewViewportFit()
    if (centerAfterPreviewLoad.value) {
      centerAfterPreviewLoad.value = false
      centerPreviewImage()
    }
  })
}

function queuePreviewRender() {
  if (previewRenderFrame != null) return
  previewRenderFrame = window.requestAnimationFrame(() => {
    previewRenderFrame = null
    renderPreview()
  })
}

function renderPreview() {
  const source = previewSource.value
  const canvas = previewCanvasRef.value
  if (source && canvas) {
    renderSourceCanvas(source, canvas)
    renderPreviewMinimap()
    nextTick(updatePreviewViewportOverlay)
  }
  if (aberrationInspectorActive.value && inspectorSource.value && inspectorCanvasRef.value) {
    renderSourceCanvas(inspectorSource.value, inspectorCanvasRef.value)
  }
}

function renderSourceCanvas(source, canvas) {
  const { pixels, width, height, channels } = source
  if (canvas.width !== width) canvas.width = width
  if (canvas.height !== height) canvas.height = height

  const context = canvas.getContext('2d', { alpha: false })
  if (!context) return
  const image = context.createImageData(width, height)
  const target = image.data
  const sharedMapper = previewByteMapper(stretch.value)
  if (!sharedMapper) return
  const channelMappers = channels === 3
    ? histogramChannels.map((channel) => previewByteMapper(
      usesChannelStretch.value ? stretchForChannel(channel.key) : stretchForLinkedChannel(channel.key)
    ) || sharedMapper)
    : [sharedMapper, sharedMapper, sharedMapper]
  const channelOffsets = channels === 3
    ? histogramChannels.map((channel) => Number(channelWhiteBalanceOffsets.value[channel.key]) || 0)
    : [0, 0, 0]

  let sourceIndex = 0
  for (let targetIndex = 0; targetIndex < target.length; targetIndex += 4) {
    const red = channelMappers[0](pixels[sourceIndex] - channelOffsets[0])
    const green = channels === 3 ? channelMappers[1](pixels[sourceIndex + 1] - channelOffsets[1]) : red
    const blue = channels === 3 ? channelMappers[2](pixels[sourceIndex + 2] - channelOffsets[2]) : red
    target[targetIndex] = red
    target[targetIndex + 1] = green
    target[targetIndex + 2] = blue
    target[targetIndex + 3] = 255
    sourceIndex += channels
  }
  context.putImageData(image, 0, 0)
}

function getPreviewPngFilename() {
  const filePath = summary.value?.path
  const fallbackName = `fits-${selectedHdu.value}`
  const filename = String(filePath || fallbackName)
    .split(/[\\/]/)
    .pop()
    .replace(/\.[^.]+$/, '') || fallbackName
  return `${filename}_preview.png`
}

async function createPreviewPngBlob() {
  const source = previewSource.value
  const canvas = previewCanvasRef.value
  if (!source || !canvas || !summary.value) return null

  if (previewRenderFrame != null) {
    window.cancelAnimationFrame(previewRenderFrame)
    previewRenderFrame = null
  }
  renderSourceCanvas(source, canvas)
  const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'))
  if (!blob) throw new Error('Could not encode the preview canvas as PNG.')
  return blob
}

async function savePreviewPng() {
  if (previewPngSaving.value || previewSessionSaving.value) return
  previewPngSaving.value = true

  try {
    const blob = await createPreviewPngBlob()
    if (!blob) return
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = getPreviewPngFilename()
    document.body.append(link)
    link.click()
    link.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
    showToast?.(t('fits.previewPngSaved'), 'success')
  } catch {
    showToast?.(t('fits.previewPngSaveError'), 'error')
  } finally {
    previewPngSaving.value = false
  }
}

async function openSavePreviewToSession() {
  if (previewPngSaving.value || previewSessionSaving.value) return
  if (savePreviewToSessionPickerVisible.value) {
    closeSavePreviewToSessionPicker()
    return
  }
  savePreviewToSessionPickerVisible.value = true
  previewSessionsLoading.value = true
  selectedPreviewSessionId.value = null
  previewSessionOptions.value = []
  try {
    const response = await axios.get('/api/v1/sessions/')
    previewSessionOptions.value = (Array.isArray(response.data) ? response.data : [])
      .map((session) => ({
        ...session,
        displayName: [session.title, session.object_name, session.start_time ? new Date(session.start_time).toLocaleDateString() : null]
          .filter(Boolean)
          .join(' · ')
      }))
      .sort((a, b) => {
        const createdAtA = Date.parse(a.created_at ?? '')
        const createdAtB = Date.parse(b.created_at ?? '')
        return (Number.isFinite(createdAtB) ? createdAtB : 0) - (Number.isFinite(createdAtA) ? createdAtA : 0)
      })
    const currentSessionId = summary.value?.session_id
    selectedPreviewSessionId.value = previewSessionOptions.value.some((session) => session.id === currentSessionId)
      ? currentSessionId
      : null
  } catch {
    closeSavePreviewToSessionPicker()
    showToast?.(t('fits.pngAddToSessionError'), 'error')
  } finally {
    previewSessionsLoading.value = false
  }
}

function closeSavePreviewToSessionPicker() {
  if (previewSessionSaving.value) return
  savePreviewToSessionPickerVisible.value = false
  selectedPreviewSessionId.value = null
}

async function savePreviewToSession() {
  const sessionId = selectedPreviewSessionId.value
  if (!sessionId || previewPngSaving.value || previewSessionSaving.value) return

  previewSessionSaving.value = true
  try {
    const blob = await createPreviewPngBlob()
    if (!blob) return
    const file = new File([blob], getPreviewPngFilename(), { type: 'image/png' })
    const formData = new FormData()
    formData.append('file', file)
    formData.append('description', '')
    await axios.post(`/api/v1/upload/session/${sessionId}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    try {
      const response = await axios.get(`/api/v1/sessions/${sessionId}`)
      sessionStore.setSessionPhotos(sessionId, response.data?.photos || [])
    } catch (error) {
      console.warn('Could not refresh session photos after saving preview', error)
    }
    savePreviewToSessionPickerVisible.value = false
    selectedPreviewSessionId.value = null
    showToast?.(t('fits.pngAddedToSession'), 'success')
  } catch {
    showToast?.(t('fits.pngAddToSessionError'), 'error')
  } finally {
    previewSessionSaving.value = false
  }
}

function previewByteMapper(settings) {
  const black = Number(settings?.black)
  const white = Number(settings?.white)
  const range = white - black
  if (!Number.isFinite(black) || !Number.isFinite(white) || range <= 0) return null

  const inverseRange = 1 / range
  const midtone = Math.min(0.999, Math.max(0.001, Number(settings?.midtone ?? 0.5)))
  const applyMidtone = Math.abs(midtone - 0.5) >= 0.001
  const mode = stretch.value.mode
  const invert = stretch.value.invert
  const asinhScale = Math.asinh(10)

  return (value) => {
    if (!Number.isFinite(value)) return 0
    let normalized = Math.min(1, Math.max(0, (value - black) * inverseRange))
    if (applyMidtone) {
      const denominator = ((2 * midtone - 1) * normalized) - midtone
      normalized = denominator ? ((midtone - 1) * normalized) / denominator : 0
      normalized = Math.min(1, Math.max(0, normalized))
    }
    if (mode === 'log') normalized = Math.log1p(9 * normalized) / Math.log(10)
    if (mode === 'asinh') normalized = Math.asinh(10 * normalized) / asinhScale
    if (invert) normalized = 1 - normalized
    return Math.round(normalized * 255)
  }
}

async function importFits() {
  loading.value = true
  pixel.value = null
  try {
    const response = await axios.post('/api/v1/fits/import', { path: fitsPath.value.trim() })
    summary.value = response.data
    selectedHdu.value = response.data.selected_hdu
    await loadHduData()
  } catch (err) {
    showFitsError(err, 'fits.importError')
  } finally {
    loading.value = false
  }
}

async function selectFitsFile() {
  selectingFitsFile.value = true
  try {
    const response = await axios.post('/api/v1/system/select-file')
    if (response.data?.path) fitsPath.value = response.data.path
  } catch (err) {
    showFitsError(err, 'fits.selectFileError')
  } finally {
    selectingFitsFile.value = false
  }
}

async function loadHduData() {
  if (!summary.value || selectedHdu.value == null) return
  tiltAnalysis.value = null
  tiltVisible.value = false
  starDetection.value = null
  starsVisible.value = false
  clearInspectorSource()
  autoWhiteBalanceSnapshot.value = null
  clearPreviewSources()
  previewMaxSize.value = fitPreviewMaxSize
  linkedStretch.value = true
  await loadHeader()
  debayerPreview.value = isBayerRaw.value
  await loadHistogram()
  applyDefaultStretch()
  await loadPreview()
}

async function loadHeader() {
  const response = await axios.get(`/api/v1/fits/${summary.value.file_id}/hdus/${selectedHdu.value}/header`)
  headerCards.value = response.data
}

async function loadHistogram() {
  const response = await axios.get(`/api/v1/fits/${summary.value.file_id}/hdus/${selectedHdu.value}/histogram?bins=4096`)
  histogram.value = response.data
  histogramZoom.value = 1
  rebuildChannelHistograms()
}

async function loadPreview(options = {}) {
  if (!summary.value || selectedHdu.value == null) return
  const maxSize = Math.max(64, Number(options.maxSize ?? preferredPreviewMaxSize()))
  const cacheKey = previewSourceCacheKey(maxSize)
  const cachedSource = !options.force ? previewSourceCache.get(cacheKey) : null
  if (cachedSource) {
    applyPreviewSource(cachedSource)
    return
  }

  previewRequestController?.abort()
  const controller = new AbortController()
  previewRequestController = controller
  const requestSequence = ++previewRequestSequence
  previewLoading.value = true
  try {
    const response = await axios.get(
      `/api/v1/fits/${summary.value.file_id}/hdus/${selectedHdu.value}/preview-data`,
      {
        params: {
          max_size: maxSize,
          debayer: debayerPreview.value && isBayerRaw.value
        },
        responseType: 'arraybuffer',
        signal: controller.signal
      }
    )
    const width = Number(response.headers['x-fits-preview-width'])
    const height = Number(response.headers['x-fits-preview-height'])
    const channels = Number(response.headers['x-fits-preview-channels'])
    const pixels = new Float32Array(response.data)
    const expectedLength = width * height * channels
    if (!Number.isInteger(width) || !Number.isInteger(height) || ![1, 3].includes(channels) || pixels.length !== expectedLength) {
      throw new Error(t('fits.invalidPreviewData'))
    }
    if (requestSequence !== previewRequestSequence) return

    const source = markRaw({
      pixels,
      width,
      height,
      channels,
      maxSize,
      debayered: Boolean(debayerPreview.value && isBayerRaw.value)
    })
    if (isPreviewSourceCacheable(source)) previewSourceCache.set(cacheKey, source)
    applyPreviewSource(source)
  } catch (err) {
    if (err.code === 'ERR_CANCELED' || controller.signal.aborted) return
    showFitsError(err, 'fits.previewLoadError')
  } finally {
    if (requestSequence === previewRequestSequence) previewLoading.value = false
  }
}

function resetStretch() {
  autoWhiteBalanceSnapshot.value = null
  applyDefaultStretch()
  queuePreviewRender()
}

function applyDefaultStretch() {
  const black = percentileToHistogramValue(defaultStretchPercentiles.black)
  const white = percentileToHistogramValue(defaultStretchPercentiles.white)
  const min = histogramMinValue.value
  const max = histogramMaxValue.value
  stretch.value = {
    ...defaultStretch,
    black: Number.isFinite(black) ? black : min,
    white: Number.isFinite(white) && white > black ? white : max
  }
  channelStretch.value = createChannelStretch(stretch.value)
  channelStretchDeltas.value = createChannelStretchDeltas()
  channelWhiteBalanceOffsets.value = createChannelWhiteBalanceOffsets()
}

async function setFitZoom() {
  zoomPreset.value = 'fit'
  previewZoom.value = 1
  const cachedSource = previewSourceCache.get(previewSourceCacheKey(fitPreviewMaxSize))
  if (cachedSource) {
    applyPreviewSource(cachedSource)
  } else if (!previewSource.value || previewSource.value.maxSize !== fitPreviewMaxSize) {
    await loadPreview({ maxSize: fitPreviewMaxSize })
  }
  nextTick(() => {
    if (!previewScrollRef.value) return
    previewScrollRef.value.scrollLeft = 0
    previewScrollRef.value.scrollTop = 0
    updatePreviewViewportFit()
  })
}

async function setActualZoom() {
  zoomPreset.value = 'actual'
  previewZoom.value = 1
  centerAfterPreviewLoad.value = true
  if (!previewSource.value || previewSource.value.maxSize < actualPreviewMaxSize.value) {
    await loadPreview({ maxSize: actualPreviewMaxSize.value })
    return
  }
  nextTick(centerPreviewImage)
}

function setPreviewZoom(value) {
  zoomPreset.value = 'custom'
  previewZoom.value = Number(value)
}

function preservePreviewCenter(newZoom, oldZoom) {
  const element = previewScrollRef.value
  if (!element || !oldZoom || !newZoom) return

  const anchor = previewZoomAnchor.value
  if (anchor) {
    previewZoomAnchor.value = null
    nextTick(() => {
      updatePreviewViewportFit()
      element.scrollLeft = anchor.imageX * newZoom - anchor.viewportX
      element.scrollTop = anchor.imageY * newZoom - anchor.viewportY
      updatePreviewViewportOverlay()
    })
    return
  }

  const center = previewViewportCenterToImagePoint()
  if (!center) return

  nextTick(() => {
    updatePreviewViewportFit()
    element.scrollLeft = center.imageX * newZoom - element.clientWidth / 2
    element.scrollTop = center.imageY * newZoom - element.clientHeight / 2
    updatePreviewViewportOverlay()
  })
}

function updatePreviewViewportFit() {
  const element = previewScrollRef.value
  if (!element || !previewNaturalWidth.value || !previewNaturalHeight.value) {
    previewFitsViewport.value = false
    return
  }

  previewFitsViewport.value =
    previewNaturalWidth.value * previewZoom.value <= element.clientWidth &&
    previewNaturalHeight.value * previewZoom.value <= element.clientHeight
  updatePreviewViewportOverlay()
}

function centerPreviewImage() {
  const element = previewScrollRef.value
  if (!element || !previewNaturalWidth.value || !previewNaturalHeight.value) return

  updatePreviewViewportFit()
  element.scrollLeft = Math.max(0, (previewNaturalWidth.value * previewZoom.value - element.clientWidth) / 2)
  element.scrollTop = Math.max(0, (previewNaturalHeight.value * previewZoom.value - element.clientHeight) / 2)
  updatePreviewViewportOverlay()
}

function updatePreviewViewportOverlay() {
  const element = previewScrollRef.value
  const image = element?.querySelector('.fits-preview-image')
  if (!element || !image) {
    previewViewportBox.value = { left: 0, top: 0, width: 0, height: 0, imageWidth: 0, imageHeight: 0 }
    imageOverlayBox.value = { left: 0, top: 0, width: 0, height: 0 }
    return
  }

  const elementRect = element.getBoundingClientRect()
  const imageRect = image.getBoundingClientRect()
  if (!imageRect.width || !imageRect.height) return

  const imageLeft = element.scrollLeft + imageRect.left - elementRect.left
  const imageTop = element.scrollTop + imageRect.top - elementRect.top
  imageOverlayBox.value = {
    left: imageLeft,
    top: imageTop,
    width: imageRect.width,
    height: imageRect.height
  }
  const viewportLeft = element.scrollLeft
  const viewportTop = element.scrollTop
  const visibleLeft = Math.min(imageRect.width, Math.max(0, viewportLeft - imageLeft))
  const visibleTop = Math.min(imageRect.height, Math.max(0, viewportTop - imageTop))
  const visibleRight = Math.min(imageRect.width, Math.max(0, viewportLeft + element.clientWidth - imageLeft))
  const visibleBottom = Math.min(imageRect.height, Math.max(0, viewportTop + element.clientHeight - imageTop))

  previewViewportBox.value = {
    left: visibleLeft,
    top: visibleTop,
    width: Math.max(0, visibleRight - visibleLeft),
    height: Math.max(0, visibleBottom - visibleTop),
    imageWidth: imageRect.width,
    imageHeight: imageRect.height
  }
}

function renderPreviewMinimap() {
  const sourceCanvas = previewCanvasRef.value
  const minimapCanvas = previewMinimapCanvasRef.value
  const dimensions = previewMinimapDimensions.value
  if (!sourceCanvas || !minimapCanvas || !dimensions.width || !dimensions.height) return

  if (minimapCanvas.width !== dimensions.width) minimapCanvas.width = dimensions.width
  if (minimapCanvas.height !== dimensions.height) minimapCanvas.height = dimensions.height

  const context = minimapCanvas.getContext('2d', { alpha: false })
  if (!context) return
  context.clearRect(0, 0, dimensions.width, dimensions.height)
  context.drawImage(sourceCanvas, 0, 0, dimensions.width, dimensions.height)
}

function previewViewportCenterToImagePoint() {
  const element = previewScrollRef.value
  const image = element?.querySelector('.fits-preview-image')
  if (!element || !image || !previewNaturalWidth.value || !previewNaturalHeight.value) return null

  const elementRect = element.getBoundingClientRect()
  const imageRect = image.getBoundingClientRect()
  if (!imageRect.width || !imageRect.height) return null

  const viewportCenterX = elementRect.left + element.clientWidth / 2
  const viewportCenterY = elementRect.top + element.clientHeight / 2
  const ratioX = Math.min(1, Math.max(0, (viewportCenterX - imageRect.left) / imageRect.width))
  const ratioY = Math.min(1, Math.max(0, (viewportCenterY - imageRect.top) / imageRect.height))

  return {
    imageX: ratioX * previewNaturalWidth.value,
    imageY: ratioY * previewNaturalHeight.value
  }
}

function handlePreviewPointerDown(event) {
  if (previewTool.value !== 'pan') return
  startPan(event)
}

function handlePreviewPointerMove(event) {
  previewZoomsOut.value = previewTool.value === 'zoom' && event.shiftKey

  if (previewTool.value === 'pan') {
    movePan(event)
    return
  }

  if (previewTool.value === 'pointer') {
    updateHoverPixel(event)
  }
}

function handlePreviewPointerLeave(event) {
  endPan(event)
  previewZoomsOut.value = false
  hoverPixel.value = null
}

function handlePreviewClick(event) {
  if (previewTool.value !== 'zoom' || event.button !== 0) return
  zoomPreviewAtEvent(event, event.shiftKey ? previewZoom.value / 1.4 : previewZoom.value * 1.4, {
    centerAfter: event.shiftKey
  })
}

function zoomPreviewAtEvent(event, nextZoom, options = {}) {
  const imagePoint = previewEventToImagePoint(event)
  if (!imagePoint) return

  const next = Math.min(4, Math.max(0.25, nextZoom))
  if (Math.abs(next - previewZoom.value) < 0.001) return

  previewZoomAnchor.value = options.centerAfter ? null : imagePoint
  zoomPreset.value = 'custom'
  previewZoom.value = next
  if (options.centerAfter) nextTick(centerPreviewImage)
  event.preventDefault()
}

function previewEventToImagePoint(event) {
  const element = previewScrollRef.value
  const image = element?.querySelector('.fits-preview-image')
  if (!element || !image || !previewNaturalWidth.value || !previewNaturalHeight.value) return null

  const imageRect = image.getBoundingClientRect()
  const elementRect = element.getBoundingClientRect()
  const ratioX = (event.clientX - imageRect.left) / imageRect.width
  const ratioY = (event.clientY - imageRect.top) / imageRect.height
  if (ratioX < 0 || ratioX > 1 || ratioY < 0 || ratioY > 1) return null

  return {
    imageX: ratioX * previewNaturalWidth.value,
    imageY: ratioY * previewNaturalHeight.value,
    viewportX: event.clientX - elementRect.left,
    viewportY: event.clientY - elementRect.top
  }
}

function previewImagePointToFitsPixel(point) {
  const shape = selectedHduSummary.value?.shape
  if (!Array.isArray(shape) || shape.length < 2 || !previewNaturalWidth.value || !previewNaturalHeight.value) return null

  const height = Number(shape[shape.length - 2])
  const width = Number(shape[shape.length - 1])
  if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0 || height <= 0) return null

  return {
    x: Math.min(width - 1, Math.max(0, Math.floor((point.imageX / previewNaturalWidth.value) * width))),
    y: Math.min(height - 1, Math.max(0, Math.floor((point.imageY / previewNaturalHeight.value) * height)))
  }
}

async function updateHoverPixel(event) {
  const point = previewEventToImagePoint(event)
  const element = previewScrollRef.value
  const coordinates = point ? previewImagePointToFitsPixel(point) : null
  if (!element || !coordinates || !summary.value || selectedHdu.value == null) {
    hoverPixel.value = null
    return
  }

  const opensLeft = point.viewportX > element.clientWidth * 0.62
  hoverPixelPlacement.value = opensLeft ? 'left' : 'right'
  hoverPixelPosition.value = {
    x: element.scrollLeft + point.viewportX + (opensLeft ? -14 : 14),
    y: element.scrollTop + point.viewportY + 14
  }

  const displayChannels = previewChannelsAtPoint(point)
  const key = `${selectedHdu.value}:${coordinates.x}:${coordinates.y}`
  const now = Date.now()
  if (hoverPixelRequest.value.key === key || now - hoverPixelRequest.value.lastAt < 80) return

  const sequence = hoverPixelRequest.value.sequence + 1
  hoverPixelRequest.value = { key, lastAt: now, sequence }

  try {
    const response = await axios.get(
      `/api/v1/fits/${summary.value.file_id}/hdus/${selectedHdu.value}/pixel`,
      { params: coordinates }
    )
    if (hoverPixelRequest.value.sequence === sequence) {
      hoverPixel.value = displayChannels.length > 1
        ? { ...response.data, displayChannels }
        : response.data
    }
  } catch (err) {
    if (hoverPixelRequest.value.sequence === sequence) hoverPixel.value = null
  }
}

function previewChannelsAtPoint(point) {
  const source = previewSource.value
  if (!source || source.channels !== 3 || !source.width || !source.height) return []

  const x = Math.min(source.width - 1, Math.max(0, Math.floor(point.imageX)))
  const y = Math.min(source.height - 1, Math.max(0, Math.floor(point.imageY)))
  const index = ((y * source.width) + x) * source.channels
  return [
    source.pixels[index],
    source.pixels[index + 1],
    source.pixels[index + 2]
  ]
}

function startPan(event) {
  if (event.button !== 0 || !previewScrollRef.value || previewTool.value !== 'pan') return
  const element = previewScrollRef.value
  isPanning.value = true
  panState.value = {
    pointerId: event.pointerId,
    startX: event.clientX,
    startY: event.clientY,
    scrollLeft: element.scrollLeft,
    scrollTop: element.scrollTop
  }
  element.setPointerCapture?.(event.pointerId)
  event.preventDefault()
}

function movePan(event) {
  if (!isPanning.value || !previewScrollRef.value || event.pointerId !== panState.value.pointerId) return
  const element = previewScrollRef.value
  element.scrollLeft = panState.value.scrollLeft - (event.clientX - panState.value.startX)
  element.scrollTop = panState.value.scrollTop - (event.clientY - panState.value.startY)
  updatePreviewViewportOverlay()
}

function endPan(event) {
  if (!isPanning.value) return
  previewScrollRef.value?.releasePointerCapture?.(event.pointerId)
  isPanning.value = false
}

function copyStretchSettings(source) {
  return {
    black: Number(source?.black ?? 0),
    white: Number(source?.white ?? 1),
    midtone: Number(source?.midtone ?? 0.5)
  }
}

function createChannelStretch(source) {
  return histogramChannels.reduce((result, channel) => {
    result[channel.key] = copyStretchSettings(source)
    return result
  }, {})
}

function createChannelStretchDeltas() {
  return histogramChannels.reduce((result, channel) => {
    result[channel.key] = { black: 0, white: 0, midtone: 0 }
    return result
  }, {})
}

function captureChannelStretchDeltas() {
  return histogramChannels.reduce((result, channel) => {
    const settings = stretchForChannel(channel.key)
    result[channel.key] = {
      black: Number(settings.black) - Number(stretch.value.black),
      white: Number(settings.white) - Number(stretch.value.white),
      midtone: Number(settings.midtone) - Number(stretch.value.midtone)
    }
    return result
  }, {})
}

function stretchForLinkedChannel(channelKey) {
  const delta = channelStretchDeltas.value[channelKey] || { black: 0, white: 0, midtone: 0 }
  const black = Number(stretch.value.black) + delta.black
  const candidateWhite = Number(stretch.value.white) + delta.white
  const fullSpan = histogramMaxValue.value - histogramMinValue.value
  const minGap = Number.isFinite(fullSpan) && fullSpan > 0 ? fullSpan / 1_000_000 : 0.001
  return {
    ...copyStretchSettings(stretch.value),
    black,
    white: Math.max(candidateWhite, black + minGap),
    midtone: Math.min(0.99, Math.max(0.01, Number(stretch.value.midtone) + delta.midtone))
  }
}

function syncChannelStretchDelta(channelKey) {
  if (!channelKey) return
  const settings = stretchForChannel(channelKey)
  channelStretchDeltas.value[channelKey] = {
    black: Number(settings.black) - Number(stretch.value.black),
    white: Number(settings.white) - Number(stretch.value.white),
    midtone: Number(settings.midtone) - Number(stretch.value.midtone)
  }
}

function createChannelWhiteBalanceOffsets(source = 0) {
  return histogramChannels.reduce((result, channel) => {
    result[channel.key] = typeof source === 'number' ? source : Number(source?.[channel.key]) || 0
    return result
  }, {})
}

function stretchForChannel(channelKey) {
  return channelStretch.value[channelKey] || stretch.value
}

function rebuildChannelHistograms(source = previewSource.value) {
  const edges = histogram.value.edges || []
  if (!source || source.channels !== 3 || edges.length < 2) {
    channelHistograms.value = []
    return
  }

  const min = Number(edges[0])
  const max = Number(edges[edges.length - 1])
  const bins = edges.length - 1
  const span = max - min
  if (!Number.isFinite(min) || !Number.isFinite(max) || span <= 0 || bins <= 0) {
    channelHistograms.value = []
    return
  }

  const counts = histogramChannels.map(() => Array.from({ length: bins }, () => 0))
  const pixelCount = Math.floor(source.pixels.length / source.channels)
  const stride = Math.max(1, Math.ceil(pixelCount / 2_000_000))
  const binScale = bins / span

  for (let pixelIndex = 0; pixelIndex < pixelCount; pixelIndex += stride) {
    const sourceIndex = pixelIndex * source.channels
    for (const channel of histogramChannels) {
      const value = source.pixels[sourceIndex + channel.index]
      if (!Number.isFinite(value)) continue
      const bin = Math.min(bins - 1, Math.max(0, Math.floor((value - min) * binScale)))
      counts[channel.index][bin] += 1
    }
  }

  channelHistograms.value = histogramChannels.map((channel) => ({
    key: channel.key,
    label: channel.label,
    counts: counts[channel.index],
    edges
  }))
}

function rebinnedHistogramCountsFor(counts = [], edges = [], valueOffset = 0) {
  if (!counts.length || edges.length < counts.length + 1) return []

  const range = histogramVisibleRange.value
  const targetWidth = (range.max - range.min) / histogramDisplayBins
  if (!Number.isFinite(targetWidth) || targetWidth <= 0) return []
  const offset = Number.isFinite(Number(valueOffset)) ? Number(valueOffset) : 0

  const result = Array.from({ length: histogramDisplayBins }, () => 0)
  for (let sourceIndex = 0; sourceIndex < counts.length; sourceIndex += 1) {
    const sourceLeft = edges[sourceIndex] - offset
    const sourceRight = edges[sourceIndex + 1] - offset
    const sourceWidth = sourceRight - sourceLeft
    if (!Number.isFinite(sourceWidth) || sourceWidth <= 0 || sourceRight <= range.min || sourceLeft >= range.max) continue

    const targetStart = Math.max(0, Math.floor((sourceLeft - range.min) / targetWidth))
    const targetEnd = Math.min(histogramDisplayBins - 1, Math.floor((sourceRight - range.min) / targetWidth))
    for (let targetIndex = targetStart; targetIndex <= targetEnd; targetIndex += 1) {
      const targetLeft = range.min + targetIndex * targetWidth
      const targetRight = targetLeft + targetWidth
      const overlap = Math.max(0, Math.min(sourceRight, targetRight) - Math.max(sourceLeft, targetLeft))
      if (overlap > 0) result[targetIndex] += counts[sourceIndex] * (overlap / sourceWidth)
    }
  }

  return result
}

function histogramDisplayOffsetForChannel(channelKey) {
  const whiteBalanceOffset = Number(channelWhiteBalanceOffsets.value[channelKey]) || 0
  if (!usesChannelStretch.value) return whiteBalanceOffset

  const channelBlack = Number(stretchForChannel(channelKey).black)
  const sharedBlack = Number(stretch.value.black)
  if (!Number.isFinite(channelBlack) || !Number.isFinite(sharedBlack)) return whiteBalanceOffset
  return whiteBalanceOffset + channelBlack - sharedBlack
}

function histogramCurveForCounts(counts, edges) {
  const visibleCounts = rebinnedHistogramCountsFor(counts, edges)
  const max = Math.max(...visibleCounts, 0)
  if (!max) return { areaPath: '', linePath: '' }
  return histogramCurveForVisibleCounts(visibleCounts, Math.log1p(max))
}

function histogramCurveForVisibleCounts(visibleCounts, logMax) {
  if (!visibleCounts.length || !Number.isFinite(logMax) || logMax <= 0) {
    return { areaPath: '', linePath: '' }
  }

  const lastIndex = Math.max(1, visibleCounts.length - 1)
  const points = visibleCounts.map((count, index) => ({
    x: (index / lastIndex) * 100,
    y: 100 - (count > 0 ? Math.max(2, (Math.log1p(count) / logMax) * 100) : 0)
  }))
  const linePath = smoothHistogramPath(points)
  const areaPath = linePath ? `${linePath} L 100 100 L 0 100 Z` : ''
  return { areaPath, linePath }
}

function smoothHistogramPath(points) {
  if (!points.length) return ''
  if (points.length === 1) return `M ${formatPathNumber(points[0].x)} ${formatPathNumber(points[0].y)}`

  const path = [`M ${formatPathNumber(points[0].x)} ${formatPathNumber(points[0].y)}`]
  for (let index = 0; index < points.length - 1; index += 1) {
    const previous = points[Math.max(0, index - 1)]
    const current = points[index]
    const next = points[index + 1]
    const afterNext = points[Math.min(points.length - 1, index + 2)]
    const control1 = {
      x: clampPathCoordinate(current.x + (next.x - previous.x) / 6),
      y: clampPathCoordinate(current.y + (next.y - previous.y) / 6)
    }
    const control2 = {
      x: clampPathCoordinate(next.x - (afterNext.x - current.x) / 6),
      y: clampPathCoordinate(next.y - (afterNext.y - current.y) / 6)
    }

    path.push(
      `C ${formatPathNumber(control1.x)} ${formatPathNumber(control1.y)}, ` +
      `${formatPathNumber(control2.x)} ${formatPathNumber(control2.y)}, ` +
      `${formatPathNumber(next.x)} ${formatPathNumber(next.y)}`
    )
  }

  return path.join(' ')
}

function formatPathNumber(value) {
  return Number.isFinite(value) ? Number(value.toFixed(3)) : 0
}

function clampPathCoordinate(value) {
  return Math.min(100, Math.max(0, value))
}

function histogramValueToPosition(value) {
  const min = histogramVisibleRange.value.min
  const max = histogramVisibleRange.value.max
  if (!Number.isFinite(value) || !Number.isFinite(min) || !Number.isFinite(max) || max <= min) return 0
  return Math.min(100, Math.max(0, ((value - min) / (max - min)) * 100))
}

function histogramMarkerStyle(position) {
  return { left: histogramPlotLeft(position) }
}

function histogramPlotLeft(position) {
  const ratio = Math.min(100, Math.max(0, Number(position) || 0)) / 100
  return `calc(12px + (100% - 24px) * ${ratio})`
}

function histogramPlotWidth(positionSpan) {
  const ratio = Math.min(100, Math.max(0, Number(positionSpan) || 0)) / 100
  return `calc((100% - 24px) * ${ratio})`
}

function histogramPositionToValue(position) {
  const min = histogramVisibleRange.value.min
  const max = histogramVisibleRange.value.max
  if (!Number.isFinite(position) || !Number.isFinite(min) || !Number.isFinite(max) || max <= min) return 0
  return min + (max - min) * Math.min(100, Math.max(0, position)) / 100
}

function percentileToHistogramValue(percentile) {
  const counts = histogram.value.counts || []
  const edges = histogram.value.edges || []
  const total = counts.reduce((sum, count) => sum + count, 0)
  if (!counts.length || edges.length < counts.length + 1 || !total) return 0

  const target = total * Math.min(1, Math.max(0, percentile))
  let accumulated = 0
  for (let index = 0; index < counts.length; index += 1) {
    const count = counts[index]
    const nextAccumulated = accumulated + count
    if (target <= nextAccumulated) {
      const insideBin = count > 0 ? (target - accumulated) / count : 0
      return edges[index] + (edges[index + 1] - edges[index]) * Math.min(1, Math.max(0, insideBin))
    }
    accumulated = nextAccumulated
  }

  return edges[edges.length - 1] || 0
}

function histogramValueToPercentile(value, counts = histogram.value.counts || [], edges = histogram.value.edges || []) {
  const total = counts.reduce((sum, count) => sum + count, 0)
  if (!counts.length || edges.length < counts.length + 1 || !total) return 0

  let accumulated = 0
  for (let index = 0; index < counts.length; index += 1) {
    const left = edges[index]
    const right = edges[index + 1]
    const count = counts[index]
    if (value <= right) {
      const width = right - left || 1
      const insideBin = Math.min(1, Math.max(0, (value - left) / width))
      return Math.min(1, Math.max(0, (accumulated + count * insideBin) / total))
    }
    accumulated += count
  }

  return 1
}

function histogramHandle(kind, position, label, classes, markerClasses) {
  return { kind, position, label, classes, markerClasses }
}

function channelHistogramHandles(channel) {
  const settings = stretchForChannel(channel.key)
  const series = channelHistograms.value.find((item) => item.key === channel.key)
  const counts = series?.counts || []
  const edges = series?.edges || []
  const label = channelLabel(channel)
  const blackPosition = histogramValueToPosition(settings.black)
  const whitePosition = histogramValueToPosition(settings.white)
  const midtoneValue = settings.black + (settings.white - settings.black) * settings.midtone
  const midtonePosition = histogramValueToPosition(midtoneValue)
  const colorClass = `fits-histogram-handle--${channel.key}`
  const markerColorClass = `fits-histogram-marker--${channel.key}`

  return [
    histogramHandle(
      `${channel.key}:black`,
      blackPosition,
      t('fits.channelHandleBlack', { channel: label, value: Math.round(settings.black), percentile: (histogramValueToPercentile(settings.black, counts, edges) * 100).toFixed(2) }),
      ['fits-histogram-handle--black', colorClass],
      ['fits-histogram-marker--black', markerColorClass]
    ),
    histogramHandle(
      `${channel.key}:midtone`,
      midtonePosition,
      t('fits.channelHandleMidtone', { channel: label, midtone: settings.midtone.toFixed(2), value: Math.round(midtoneValue) }),
      ['fits-histogram-handle--midtone', colorClass],
      ['fits-histogram-marker--midtone', markerColorClass]
    ),
    histogramHandle(
      `${channel.key}:white`,
      whitePosition,
      t('fits.channelHandleWhite', { channel: label, value: Math.round(settings.white), percentile: (histogramValueToPercentile(settings.white, counts, edges) * 100).toFixed(2) }),
      ['fits-histogram-handle--white', colorClass],
      ['fits-histogram-marker--white', markerColorClass]
    )
  ]
}

function channelLabel(channel) {
  return t(channel.labelKey)
}

function channelShortLabel(channel) {
  return t(channel.shortLabelKey)
}

function histogramEventToValue(event) {
  const element = histogramControlRef.value
  if (!element) return histogramVisibleRange.value.min

  const rect = element.getBoundingClientRect()
  const ratio = Math.min(1, Math.max(0, (event.clientX - rect.left) / rect.width))
  return histogramVisibleRange.value.min + (histogramVisibleRange.value.max - histogramVisibleRange.value.min) * ratio
}

function zoomHistogramIn() {
  histogramZoom.value = Math.min(maxHistogramZoom, histogramZoom.value * 2)
}

function zoomHistogramOut() {
  histogramZoom.value = Math.max(1, histogramZoom.value / 2)
}

function resetHistogramZoom() {
  histogramZoom.value = 1
}

async function applyMedianAutoWhiteBalance() {
  if (autoWhiteBalanceSnapshot.value) {
    restoreAutoWhiteBalanceSnapshot()
    return
  }

  const peaks = channelPeakValues()

  if (peaks.length !== histogramChannels.length) {
    showToast?.(t('fits.channelPeaksUnavailable'), 'warning')
    return
  }

  autoWhiteBalanceSnapshot.value = createAutoWhiteBalanceSnapshot()

  if (linkedStretch.value) {
    linkedStretch.value = false
    await nextTick()
  }

  const sortedPeaks = [...peaks].sort((left, right) => left.value - right.value)
  const targetPeak = sortedPeaks[Math.floor(sortedPeaks.length / 2)]
  const tolerance = Math.max(...peaks.map((peak) => peak.binWidth), 0) / 2
  const shifts = []
  let changed = false

  for (const peak of peaks) {
    const shift = peak.value - targetPeak.value
    if (Math.abs(shift) <= tolerance) continue

    channelWhiteBalanceOffsets.value[peak.channel.key] = shift
    changed = true
    shifts.push(`${channelShortLabel(peak.channel)} ${formatSignedPeakValue(shift)}`)
  }

  if (changed) {
    queuePreviewRender()
    showToast?.(t('fits.autoWhiteBalanceApplied', {
      target: `${channelShortLabel(targetPeak.channel)} ${formatPeakValue(targetPeak.value)}`,
      shifts: shifts.join(' · ')
    }), 'info')
  } else {
    autoWhiteBalanceSnapshot.value = null
    showToast?.(t('fits.autoWhiteBalanceNoChange'), 'info')
  }
}

function createAutoWhiteBalanceSnapshot() {
  return {
    linkedStretch: linkedStretch.value,
    activeHistogramChannel: activeHistogramChannel.value,
    stretch: { ...stretch.value },
    channelStretch: createChannelStretchSnapshot(),
    channelStretchDeltas: Object.fromEntries(Object.entries(channelStretchDeltas.value).map(([key, value]) => [key, { ...value }])),
    channelWhiteBalanceOffsets: { ...channelWhiteBalanceOffsets.value }
  }
}

function createChannelStretchSnapshot() {
  return histogramChannels.reduce((result, channel) => {
    result[channel.key] = { ...stretchForChannel(channel.key) }
    return result
  }, {})
}

function restoreAutoWhiteBalanceSnapshot() {
  const snapshot = autoWhiteBalanceSnapshot.value
  if (!snapshot) return

  stretch.value = { ...snapshot.stretch }
  channelStretch.value = Object.entries(snapshot.channelStretch).reduce((result, [key, value]) => {
    result[key] = { ...value }
    return result
  }, {})
  channelWhiteBalanceOffsets.value = createChannelWhiteBalanceOffsets(snapshot.channelWhiteBalanceOffsets)
  channelStretchDeltas.value = Object.entries(snapshot.channelStretchDeltas || {}).reduce((result, [key, value]) => {
    result[key] = { ...value }
    return result
  }, createChannelStretchDeltas())
  linkedStretch.value = snapshot.linkedStretch
  activeHistogramChannel.value = snapshot.activeHistogramChannel
  autoWhiteBalanceSnapshot.value = null
  queuePreviewRender()
  showToast?.(t('fits.autoWhiteBalanceReset'), 'info')
}

function channelPeakValues() {
  return histogramChannels
    .map((channel) => {
      const series = channelHistograms.value.find((item) => item.key === channel.key)
      const peak = channelHistogramPeak(series)
      return peak ? { channel, ...peak } : null
    })
    .filter(Boolean)
}

function channelHistogramPeak(series) {
  const counts = series?.counts || []
  const edges = series?.edges || []
  if (!counts.length || edges.length < counts.length + 1) return null

  let peakIndex = -1
  let peakCount = -Infinity
  for (let index = 0; index < counts.length; index += 1) {
    const count = Number(counts[index]) || 0
    if (count > peakCount) {
      peakCount = count
      peakIndex = index
    }
  }

  if (peakIndex < 0 || peakCount <= 0) return null
  const left = Number(edges[peakIndex])
  const right = Number(edges[peakIndex + 1])
  if (!Number.isFinite(left) || !Number.isFinite(right) || right <= left) return null

  return {
    value: (left + right) / 2,
    binWidth: right - left,
    count: peakCount
  }
}

function formatPeakValue(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '—'
  return Math.abs(number) >= 100 ? String(Math.round(number)) : number.toFixed(2)
}

function formatSignedPeakValue(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '—'
  return `${number > 0 ? '+' : ''}${formatPeakValue(number)}`
}

function startHistogramHandle(event, kind) {
  histogramDragRange.value = { ...histogramVisibleRange.value }
  histogramDrag.value = {
    pointerId: event.pointerId,
    kind
  }
  event.currentTarget.setPointerCapture?.(event.pointerId)
}

function moveHistogramHandle(event) {
  if (histogramDrag.value.pointerId !== event.pointerId || !histogramDrag.value.kind) return

  updateHistogramHandle(histogramDrag.value.kind, histogramEventToValue(event))
}

function endHistogramHandle(event) {
  if (histogramDrag.value.pointerId !== event.pointerId) return

  histogramDrag.value = {
    pointerId: null,
    kind: null
  }
  histogramDragRange.value = null
  queuePreviewRender()
}

function updateHistogramHandle(kind, value) {
  const fullSpan = histogramMaxValue.value - histogramMinValue.value
  const minGap = Number.isFinite(fullSpan) && fullSpan > 0 ? fullSpan / 1_000_000 : 0.001
  const [channelKey, stretchKey] = kind.includes(':') ? kind.split(':') : [null, kind]
  const targetStretch = channelKey ? stretchForChannel(channelKey) : stretch.value
  const blackValue = targetStretch.black
  const whiteValue = targetStretch.white

  if (stretchKey === 'black') {
    targetStretch.black = Math.min(value, whiteValue - minGap)
    syncChannelStretchDelta(channelKey)
    queuePreviewRender()
    return
  }

  if (stretchKey === 'white') {
    targetStretch.white = Math.max(value, blackValue + minGap)
    syncChannelStretchDelta(channelKey)
    queuePreviewRender()
    return
  }

  if (stretchKey === 'midtone') {
    const range = whiteValue - blackValue
    if (range <= 0) return
    targetStretch.midtone = Math.min(0.99, Math.max(0.01, (value - blackValue) / range))
    syncChannelStretchDelta(channelKey)
    queuePreviewRender()
  }
}

async function samplePixel() {
  if (!summary.value || selectedHdu.value == null) return
  pixelLoading.value = true
  try {
    const response = await axios.get(
      `/api/v1/fits/${summary.value.file_id}/hdus/${selectedHdu.value}/pixel`,
      { params: { x: pixelX.value, y: pixelY.value } }
    )
    pixel.value = response.data
  } catch (err) {
    showFitsError(err, 'fits.pixelSampleError')
  } finally {
    pixelLoading.value = false
  }
}

async function toggleTilt() {
  if (!summary.value || selectedHdu.value == null || tiltLoading.value) return
  if (tiltVisible.value) {
    tiltVisible.value = false
    return
  }
  if (tiltAnalysis.value) {
    tiltVisible.value = true
    await nextTick()
    updatePreviewViewportOverlay()
    return
  }

  tiltLoading.value = true
  const fileId = summary.value.file_id
  const hduIndex = selectedHdu.value
  try {
    const response = await axios.get(
      `/api/v1/fits/${fileId}/hdus/${hduIndex}/tilt-analysis`
    )
    if (summary.value?.file_id === fileId && selectedHdu.value === hduIndex) {
      tiltAnalysis.value = response.data
      tiltVisible.value = true
      await nextTick()
      updatePreviewViewportOverlay()
    }
  } catch (err) {
    showFitsError(err, 'fits.tiltAnalysisError')
  } finally {
    tiltLoading.value = false
  }
}

async function toggleStars() {
  if (!summary.value || selectedHdu.value == null || starsLoading.value) return
  if (starsVisible.value) {
    starsVisible.value = false
    return
  }
  if (starDetection.value) {
    starsVisible.value = true
    await nextTick()
    updatePreviewViewportOverlay()
    return
  }

  starsLoading.value = true
  const fileId = summary.value.file_id
  const hduIndex = selectedHdu.value
  try {
    const apiOrigin = import.meta.env.DEV && import.meta.env.VITE_API_TARGET
      ? import.meta.env.VITE_API_TARGET.replace(/\/$/, '')
      : ''
    const requestUrl = `${apiOrigin}/api/v1/fits/${fileId}/hdus/${hduIndex}/star-detection`
    const requestOptions = {
      cache: 'no-store',
      headers: { Accept: 'application/json' }
    }
    let response = await fetch(requestUrl, requestOptions)
    if (response.status === 404 && apiOrigin && summary.value?.path) {
      const registration = await fetch(`${apiOrigin}/api/v1/fits/import`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: summary.value.path, session_id: summary.value.session_id })
      })
      if (registration.ok) response = await fetch(requestUrl, requestOptions)
    }
    if (!response.headers.get('content-type')?.includes('application/json')) {
      throw new Error(`${t('fits.invalidStarDetectionData')} (HTTP ${response.status}, ${response.url})`)
    }
    const detection = await response.json()
    if (!response.ok) throw new Error(detection.detail || t('fits.starDetectionError'))
    if (!Array.isArray(detection?.stars) || !Number.isFinite(detection.width) || !Number.isFinite(detection.height)) {
      const fields = detection && typeof detection === 'object' ? Object.keys(detection).join(', ') : typeof detection
      throw new Error(`${t('fits.invalidStarDetectionData')} (${fields})`)
    }
    if (summary.value?.file_id === fileId && selectedHdu.value === hduIndex) {
      starDetection.value = markRaw(detection)
      starsVisible.value = true
      await nextTick()
      updatePreviewViewportOverlay()
    }
  } catch (err) {
    showFitsError(err, 'fits.starDetectionError')
  } finally {
    starsLoading.value = false
  }
}

async function toggleAberrationInspector() {
  if (!summary.value || selectedHdu.value == null || inspectorLoading.value) return
  if (aberrationInspectorActive.value) {
    aberrationInspectorActive.value = false
    await nextTick()
    updatePreviewViewportFit()
    updatePreviewViewportOverlay()
    return
  }
  aberrationInspectorActive.value = true
  if (inspectorSource.value) {
    await nextTick()
    queuePreviewRender()
    return
  }
  await loadAberrationInspector()
}

async function loadAberrationInspector() {
  if (!summary.value || selectedHdu.value == null) return
  inspectorRequestController?.abort()
  const controller = new AbortController()
  inspectorRequestController = controller
  const requestSequence = ++inspectorRequestSequence
  const fileId = summary.value.file_id
  const hduIndex = selectedHdu.value
  const debayer = debayerPreview.value && isBayerRaw.value
  inspectorLoading.value = true
  try {
    const response = await axios.get(
      `/api/v1/fits/${fileId}/hdus/${hduIndex}/aberration-inspector-data`,
      { params: { debayer }, responseType: 'arraybuffer', signal: controller.signal }
    )
    const width = Number(response.headers['x-fits-preview-width'])
    const height = Number(response.headers['x-fits-preview-height'])
    const channels = Number(response.headers['x-fits-preview-channels'])
    const pixels = new Float32Array(response.data)
    if (!Number.isInteger(width) || !Number.isInteger(height) || ![1, 3].includes(channels) || pixels.length !== width * height * channels) {
      throw new Error(t('fits.invalidPreviewData'))
    }
    if (requestSequence !== inspectorRequestSequence || summary.value?.file_id !== fileId || selectedHdu.value !== hduIndex || (debayerPreview.value && isBayerRaw.value) !== debayer) return
    inspectorSource.value = markRaw({ pixels, width, height, channels })
    await nextTick()
    queuePreviewRender()
  } catch (err) {
    if (err.code === 'ERR_CANCELED' || controller.signal.aborted) return
    aberrationInspectorActive.value = false
    showFitsError(err, 'fits.aberrationInspectorLoadError')
  } finally {
    if (requestSequence === inspectorRequestSequence) inspectorLoading.value = false
  }
}

function formatTiltFwhm(value) {
  return value == null ? '—' : `${Number(value).toFixed(2)} px`
}

function formatTiltLabel(value) {
  return value == null ? '—' : Number(value).toFixed(2)
}

function showFitsError(err, fallbackKey) {
  const detail = err.response?.data?.detail
  const message = typeof detail === 'string' && fitsErrorTranslationKeys[detail]
    ? t(fitsErrorTranslationKeys[detail])
    : detail || err.message || t(fallbackKey)
  showToast?.(message, 'error')
}

function formatShape(shape) {
  return Array.isArray(shape) && shape.length ? shape.join(' x ') : '—'
}

function formatValue(value) {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'object') return JSON.stringify(value)
  return String(value)
}

function formatPixelValue(sample) {
  if (!sample) return '—'
  if (Array.isArray(sample.displayChannels) && sample.displayChannels.length > 1) {
    return formatPixelChannels(sample.displayChannels)
  }
  if (Array.isArray(sample.channels) && sample.channels.length > 1) {
    return formatPixelChannels(sample.channels)
  }
  if (sample.value !== null && sample.value !== undefined) return String(sample.value)
  if (Array.isArray(sample.channels) && sample.channels.length) return sample.channels.join(', ')
  return '—'
}

function pixelChannelsForDisplay(sample) {
  if (Array.isArray(sample.displayChannels) && sample.displayChannels.length > 1) return sample.displayChannels
  if (Array.isArray(sample.channels) && sample.channels.length > 1) return sample.channels
  return []
}

function formatPixelChannels(channels) {
  const labels = [
    t('fits.channelShort.red'),
    t('fits.channelShort.green'),
    t('fits.channelShort.blue')
  ]
  return channels.map((value, index) => `${labels[index] || index + 1} ${formatPixelNumber(value)}`).join(' · ')
}

function formatPixelNumber(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '—'
  if (Math.abs(number) >= 100) return String(Math.round(number))
  if (Math.abs(number) >= 10) return number.toFixed(1)
  return number.toFixed(2)
}

function handlePreviewKeyDown(event) {
  if (event.key === 'Shift' && previewTool.value === 'zoom') previewZoomsOut.value = true
}

function handlePreviewKeyUp(event) {
  if (event.key === 'Shift') previewZoomsOut.value = false
}

watch(previewZoom, preservePreviewCenter)
watch(showPreviewMinimap, (visible) => {
  if (visible) nextTick(() => {
    renderPreviewMinimap()
    updatePreviewViewportOverlay()
  })
})
watch(linkedStretch, (linked) => {
  if (linked) {
    channelStretchDeltas.value = captureChannelStretchDeltas()
  } else {
    channelStretch.value = histogramChannels.reduce((result, channel) => {
      result[channel.key] = stretchForLinkedChannel(channel.key)
      return result
    }, {})
  }
  queuePreviewRender()
})
watch(canUnlinkStretch, (canUnlink) => {
  if (!canUnlink) linkedStretch.value = true
})
watch(activeHistogramChannel, (channel) => {
  if (!histogramChannels.some((item) => item.key === channel)) activeHistogramChannel.value = 'red'
})
watch(debayerPreview, () => {
  inspectorSource.value = null
  if (aberrationInspectorActive.value) loadAberrationInspector()
})
onActivated(() => {
  window.addEventListener('keydown', handlePreviewKeyDown)
  window.addEventListener('keyup', handlePreviewKeyUp)
  window.addEventListener('blur', handlePreviewKeyUp)
  window.addEventListener('resize', updatePreviewViewportFit)
  validateCachedFitsFile()
})

onDeactivated(() => {
  savePreviewToSessionPickerVisible.value = false
  window.removeEventListener('keydown', handlePreviewKeyDown)
  window.removeEventListener('keyup', handlePreviewKeyUp)
  window.removeEventListener('blur', handlePreviewKeyUp)
  window.removeEventListener('resize', updatePreviewViewportFit)
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handlePreviewKeyDown)
  window.removeEventListener('keyup', handlePreviewKeyUp)
  window.removeEventListener('blur', handlePreviewKeyUp)
  window.removeEventListener('resize', updatePreviewViewportFit)
  previewRequestController?.abort()
  inspectorRequestController?.abort()
  if (previewRenderFrame != null) window.cancelAnimationFrame(previewRenderFrame)
})

async function validateCachedFitsFile() {
  const fileId = summary.value?.file_id
  const hduIndex = selectedHdu.value
  if (!fileId || hduIndex == null) return

  try {
    await axios.get(`/api/v1/fits/${fileId}/hdus/${hduIndex}/header`)
  } catch (err) {
    if (err.response?.status !== 404 || summary.value?.file_id !== fileId) return
    summary.value = null
    fitsPath.value = FITS_FILE_PATH
    selectedHdu.value = null
    headerCards.value = []
    histogram.value = { counts: [], edges: [] }
    pixel.value = null
    tiltAnalysis.value = null
    starDetection.value = null
    clearPreviewSources()
    clearInspectorSource()
  }
}
</script>

<style scoped>
.fits-viewer-view {
  color: var(--astro-text);
}

.fits-workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 24px;
}

.fits-workspace-preview,
.fits-workspace-sidebar {
  min-width: 0;
}

@media (min-width: 1280px) {
  .fits-workspace {
    grid-template-columns: minmax(0, 1fr) 25rem;
  }
}

.fits-viewer-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.fits-viewer-muted,
.fits-empty {
  color: var(--astro-muted);
  font-size: 14px;
}

.fits-panel {
  background: var(--astro-card-bg);
  border: 1px solid var(--astro-card-border);
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 12px 32px rgba(35, 42, 58, 0.09);
}

.fits-toolbar {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto;
  gap: 12px;
  align-items: center;
}

.fits-controls,
.fits-pixel-controls {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
}

.fits-controls {
  grid-template-columns: minmax(160px, 220px) minmax(140px, 180px) auto;
  margin-bottom: 12px;
}

.fits-preview-controls-panel {
  padding: 12px;
}

.fits-tilt-overlay {
  position: absolute;
  z-index: 2;
  overflow: visible;
  pointer-events: none;
}

.fits-stars-overlay {
  position: absolute;
  z-index: 2;
  overflow: hidden;
  pointer-events: none;
}

.fits-stars-overlay circle {
  fill: none;
  stroke: #35ed37;
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.fits-stars-overlay text {
  fill: #35ed37;
  font-family: inherit;
  font-weight: 700;
  paint-order: stroke;
  stroke: rgba(0, 0, 0, 0.85);
  stroke-width: 2px;
  stroke-linejoin: round;
}

.fits-tilt-overlay-frame,
.fits-tilt-overlay-line {
  fill: none;
  stroke: rgba(255, 205, 172, 0.82);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.fits-tilt-overlay-line {
  stroke-width: 0.5;
}

.fits-tilt-overlay-arrow {
  stroke: rgba(255, 205, 172, 0.82);
  stroke-width: 1;
  stroke-linecap: round;
  vector-effect: non-scaling-stroke;
}

.fits-tilt-overlay-arrowhead {
  fill: none;
  stroke: rgba(255, 205, 172, 0.82);
  stroke-width: 1;
  stroke-linejoin: miter;
  vector-effect: non-scaling-stroke;
}

.fits-tilt-overlay-label text,
.fits-tilt-overlay-center text {
  fill: #ffe1ce;
  font-family: inherit;
  font-weight: 700;
}

.fits-tilt-overlay-label--high text {
  fill: #ffad8e;
}

.fits-tilt-results {
  display: grid;
  gap: 10px;
  margin-top: 14px;
}

.fits-analysis-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.fits-stars-summary {
  margin-top: 12px;
  font-size: 13px;
  font-weight: 600;
}

.fits-tilt-summary {
  font-size: 13px;
  font-weight: 600;
  line-height: 1.45;
}

.fits-tilt-matrix {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.fits-tilt-zone {
  display: grid;
  gap: 3px;
  min-width: 0;
  padding: 9px;
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 6px;
}

.fits-tilt-zone span,
.fits-tilt-zone small {
  color: var(--astro-muted);
  font-size: 11px;
}

.fits-tilt-zone strong {
  font-size: 15px;
}

.fits-tilt-center {
  padding-top: 9px;
  border-top: 1px solid rgba(148, 163, 184, 0.18);
  font-size: 12px;
}

.fits-tilt-footnote {
  font-size: 11px;
  line-height: 1.45;
}

.fits-preview-controls-panel .fits-controls {
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 8px;
  margin-bottom: 10px;
}

.fits-preview-controls-panel .fits-preview-actions {
  justify-content: space-between;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid rgba(148, 163, 184, 0.18);
}

.fits-session-picker-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
}

.fits-session-picker-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 6px;
}

:global(.fits-session-picker-menu .v-list) {
  padding: 6px !important;
  color: var(--astro-text) !important;
  border: 1px solid var(--astro-card-border) !important;
  border-radius: 10px !important;
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.34) !important;
}

:global(.v-theme--dark .fits-session-picker-menu .v-list) {
  background:
    radial-gradient(circle at 10% 0%, rgba(93, 125, 240, 0.12), transparent 42%),
    linear-gradient(135deg, rgba(39, 48, 68, 0.99), rgba(25, 32, 47, 0.99)) !important;
}

:global(.v-theme--light .fits-session-picker-menu .v-list) {
  background:
    radial-gradient(circle at 10% 0%, rgba(202, 226, 255, 0.42), transparent 44%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.99), rgba(244, 247, 252, 0.99)) !important;
}

:global(.fits-session-picker-menu .v-list-item) {
  min-height: 46px;
  color: var(--astro-text) !important;
  border-radius: 8px !important;
}

:global(.fits-session-picker-menu .v-list-item__overlay) {
  opacity: 0 !important;
}

:global(.fits-session-picker-menu .v-list-item:hover) {
  background: rgba(212, 220, 241, 0.09) !important;
}

:global(.v-theme--light .fits-session-picker-menu .v-list-item:hover) {
  background: rgba(65, 83, 123, 0.07) !important;
}

:global(.v-theme--dark .fits-session-picker-menu .v-list-item--active) {
  color: #ffffff !important;
  background: rgba(93, 125, 240, 0.24) !important;
}

:global(.v-theme--light .fits-session-picker-menu .v-list-item--active) {
  color: var(--astro-primary-dark) !important;
  background: rgba(74, 116, 223, 0.13) !important;
}

.fits-preview-toggle-row {
  grid-column: 1 / -1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-width: 0;
  width: 100%;
  white-space: nowrap;
}

.fits-preview-controls-panel .fits-invert-control {
  min-height: 28px;
  margin-top: -6px;
  flex: 0 0 auto;
}

.fits-zoom-preset-toggle,
.fits-preview-tool-toggle {
  flex: 0 0 auto;
}

.fits-pixel-controls {
  grid-template-columns: 1fr 1fr auto;
}

.fits-panel-title {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
  font-size: 16px;
  font-weight: 700;
}

.fits-preview-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

@media (max-width: 620px) {
  .fits-session-picker-row {
    grid-template-columns: minmax(0, 1fr);
  }

  .fits-session-picker-actions {
    justify-content: flex-end;
  }
}

.fits-preview-actions .v-switch {
  flex: 0 0 auto;
}

.fits-histogram-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  margin-left: auto;
}

.fits-linked-stretch-control {
  flex: 0 0 auto;
  min-height: 34px;
  margin-right: 2px;
}

.fits-channel-toggle {
  flex: 0 0 auto;
  height: 34px;
  gap: 4px;
  background: transparent;
  border: 0;
}

.fits-channel-toggle .fits-channel-toggle-btn {
  width: 34px;
  min-width: 34px;
  height: 34px;
  padding: 0;
  border-radius: 6px;
  color: #ffffff;
  font-size: 13px;
  font-weight: 800;
}

.fits-channel-toggle :deep(.v-btn__overlay),
.fits-channel-toggle :deep(.v-btn__underlay) {
  background: transparent;
  opacity: 0;
}

.fits-channel-toggle-btn--red {
  background: rgba(222, 58, 58, 0.7);
  border-color: rgba(255, 128, 128, 0.65);
}

.fits-channel-toggle-btn--green {
  background: rgba(39, 168, 82, 0.74);
  border-color: rgba(128, 255, 170, 0.65);
}

.fits-channel-toggle-btn--blue {
  background: rgba(58, 98, 218, 0.76);
  border-color: rgba(132, 172, 255, 0.65);
}

.fits-channel-toggle .fits-channel-toggle-btn.v-btn--active {
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.34),
    0 8px 18px rgba(0, 0, 0, 0.18);
}

.fits-channel-toggle.v-btn-toggle--disabled .fits-channel-toggle-btn {
  opacity: 0.35;
}

.fits-histogram-zoom-btn {
  width: 34px;
  min-width: 34px;
  height: 34px;
  border-radius: 6px;
}

.fits-sliders {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}

.fits-zoom-controls {
  display: grid;
  grid-template-columns: auto minmax(180px, 1fr) 56px;
  gap: 12px;
  align-items: center;
  margin-bottom: 12px;
}

.fits-preview-controls-panel .fits-zoom-controls {
  grid-template-columns: minmax(0, 1fr) 44px;
  gap: 8px;
  margin-bottom: 0;
}

.fits-preview-tool-toggle .v-btn {
  min-width: 32px;
  padding: 0 6px;
}

:deep(.fits-zoom-preset-toggle > .v-btn),
:deep(.fits-preview-tool-toggle > .v-btn) {
  height: 28px !important;
  min-height: 28px;
  max-height: 28px;
}

.fits-zoom-value {
  color: var(--astro-muted);
  font-size: 13px;
  text-align: right;
}

.fits-preview-frame {
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  height: min(72vh, 760px);
  min-height: 520px;
  border-radius: 10px;
  overflow: hidden;
}

.fits-viewer-view--dark .fits-preview-frame.main-photo-column {
  background:
    radial-gradient(circle at 50% 45%, rgba(212, 220, 241, 0.08), transparent 36%),
    radial-gradient(circle at 18% 0%, rgba(72, 89, 132, 0.32), transparent 34%),
    linear-gradient(135deg, rgba(21, 26, 36, 0.96), rgba(14, 18, 26, 0.98)) !important;
  border: 1px solid rgba(190, 202, 232, 0.08) !important;
  box-shadow: inset 0 1px 0 rgba(212, 220, 241, 0.04) !important;
}

.fits-viewer-view--light .fits-preview-frame.main-photo-column {
  background:
    radial-gradient(circle at 50% 45%, rgba(74, 116, 223, 0.08), transparent 38%),
    radial-gradient(circle at 18% 0%, rgba(255, 219, 205, 0.42), transparent 34%),
    radial-gradient(circle at 86% 8%, rgba(202, 226, 255, 0.58), transparent 36%),
    linear-gradient(135deg, rgba(248, 246, 242, 0.96), rgba(238, 243, 250, 0.98)) !important;
  border: 1px solid rgba(132, 143, 160, 0.14) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.84) !important;
}

.fits-viewer-view--dark .fits-preview-image.main-photo-img {
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.34) !important;
}

.fits-viewer-view--light .fits-preview-image.main-photo-img {
  box-shadow: 0 18px 46px rgba(35, 42, 58, 0.18) !important;
}

.fits-preview-loading {
  position: absolute;
  z-index: 4;
  color: rgb(var(--v-theme-primary));
  pointer-events: none;
}

.fits-inspector-view {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  padding: 8px;
  overflow: auto;
}

.fits-inspector-image {
  display: block;
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  image-rendering: auto;
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.34);
}

.fits-preview-scroll {
  position: absolute;
  inset: 0;
  display: flex;
  overflow: auto;
  user-select: none;
  touch-action: none;
}

.fits-preview-scroll--pan {
  cursor: grab;
}

.fits-preview-scroll--dragging {
  cursor: grabbing;
}

.fits-preview-scroll--zoom {
  cursor: zoom-in;
}

.fits-preview-scroll--zoom-out {
  cursor: zoom-out;
}

.fits-preview-scroll--pointer {
  cursor: default;
}

.fits-preview-pixel-tooltip {
  position: absolute;
  z-index: 2;
  pointer-events: none;
  padding: 5px 8px;
  border: 1px solid rgba(184, 195, 220, 0.28);
  border-radius: 6px;
  background: rgba(10, 14, 24, 0.9);
  color: var(--astro-text);
  font-size: 12px;
  line-height: 1.2;
  white-space: nowrap;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.22);
}

.fits-preview-pixel-tooltip-grid {
  display: grid;
  grid-template-columns: max-content max-content max-content;
  column-gap: 6px;
  align-items: baseline;
  font-variant-numeric: tabular-nums;
}

.fits-preview-pixel-tooltip-coordinates {
  grid-row: 1;
}

.fits-preview-minimap {
  position: absolute;
  top: 12px;
  right: 28px;
  z-index: 3;
  padding: 1.33px;
  pointer-events: none;
  background: rgba(5, 7, 11, 0.72);
  border: 1px solid rgba(184, 195, 220, 0.34);
  border-radius: 4px;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35);
}

.fits-preview-minimap-image {
  display: block;
  border-radius: 2px;
  opacity: 0.92;
}

.fits-preview-minimap-viewport {
  position: absolute;
  border: 0.67px solid #ff3d20;
  border-radius: 2px;
  box-shadow: 0 0 0 1px rgba(5, 7, 11, 0.78);
}

.fits-preview-stage {
  display: flex;
  align-items: center;
  justify-content: center;
  width: max-content;
  height: max-content;
  min-width: 100%;
  min-height: 100%;
}

.fits-preview-stage--fit {
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}

.fits-preview-image {
  display: block;
  flex: 0 0 auto;
  width: auto;
  max-width: none;
  max-height: none;
  object-fit: contain;
  image-rendering: auto;
  pointer-events: none;
  user-select: none;
}

.fits-preview-image--fit {
  max-width: 100%;
  max-height: 72vh;
}

.fits-kv-list {
  display: grid;
  gap: 8px;
}

.fits-kv-row {
  display: grid;
  grid-template-columns: 112px minmax(0, 1fr);
  gap: 10px;
  align-items: baseline;
  font-size: 13px;
}

.fits-kv-row span {
  color: var(--astro-muted);
}

.fits-kv-row strong {
  overflow-wrap: anywhere;
  font-weight: 600;
}

.fits-json {
  max-height: 220px;
  margin-top: 12px;
  padding: 12px;
  overflow: auto;
  border-radius: 6px;
  background: rgba(10, 14, 24, 0.82);
  color: #dfe7ff;
  font-size: 12px;
}

.fits-histogram {
  position: relative;
  height: 135px;
  padding: 12px 12px 14px;
  background:
    linear-gradient(rgba(255, 255, 255, 0.055) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.045) 1px, transparent 1px),
    rgba(4, 5, 8, 0.92);
  background-size: 100% 25%, 12.5% 100%, auto;
  border-radius: 6px;
  overflow: hidden;
}

.fits-viewer-view--light .fits-histogram {
  background:
    linear-gradient(rgba(106, 121, 151, 0.12) 1px, transparent 1px),
    linear-gradient(90deg, rgba(106, 121, 151, 0.10) 1px, transparent 1px),
    #eef1f5;
  background-size: 100% 25%, 12.5% 100%, auto;
}

.fits-viewer-view--light .fits-histogram-curve--mono .fits-histogram-area {
  fill: rgba(80, 88, 104, 0.38);
}

.fits-viewer-view--light .fits-histogram-curve--mono .fits-histogram-line {
  stroke: rgba(42, 48, 60, 0.72);
}

.fits-viewer-view--light .fits-histogram-curve--channel {
  mix-blend-mode: normal;
  opacity: 0.34;
}

.fits-viewer-view--light .fits-histogram-curve--channel.fits-histogram-curve--active {
  opacity: 0.9;
}

.fits-viewer-view--light .fits-histogram-curve--red .fits-histogram-area {
  fill: rgba(235, 56, 64, 0.32);
}

.fits-viewer-view--light .fits-histogram-curve--red .fits-histogram-line {
  stroke: rgba(235, 56, 64, 0.92);
}

.fits-viewer-view--light .fits-histogram-curve--green .fits-histogram-area {
  fill: rgba(34, 166, 84, 0.32);
}

.fits-viewer-view--light .fits-histogram-curve--green .fits-histogram-line {
  stroke: rgba(34, 166, 84, 0.92);
}

.fits-viewer-view--light .fits-histogram-curve--blue .fits-histogram-area {
  fill: rgba(54, 96, 218, 0.32);
}

.fits-viewer-view--light .fits-histogram-curve--blue .fits-histogram-line {
  stroke: rgba(54, 96, 218, 0.92);
}

.fits-histogram-window {
  position: absolute;
  top: 12px;
  bottom: 14px;
  z-index: 3;
  background:
    linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.04),
      rgba(255, 255, 255, 0.13),
      rgba(255, 255, 255, 0.04)
    );
  border-left: 1px solid rgba(255, 255, 255, 0.44);
  border-right: 1px solid rgba(255, 255, 255, 0.44);
  mix-blend-mode: screen;
  pointer-events: none;
}

.fits-histogram-marker {
  position: absolute;
  top: 12px;
  bottom: 14px;
  z-index: 4;
  width: 2px;
  transform: translateX(-1px);
  pointer-events: none;
}

.fits-histogram-marker--black {
  background: #9aa0aa;
}

.fits-histogram-marker--white {
  background: #ffffff;
}

.fits-histogram-marker--midtone {
  width: 1px;
  background: rgba(218, 218, 218, 0.95);
}

.fits-histogram--inverted .fits-histogram-window {
  background:
    linear-gradient(
      90deg,
      rgba(211, 184, 230, 0.12),
      rgba(255, 255, 255, 0.2),
      rgba(211, 184, 230, 0.12)
    );
}

.fits-histogram-window--red {
  border-color: rgba(255, 128, 128, 0.58);
}

.fits-histogram-window--green {
  border-color: rgba(128, 255, 170, 0.58);
}

.fits-histogram-window--blue {
  border-color: rgba(132, 172, 255, 0.58);
}

.fits-histogram-curve {
  position: absolute;
  inset: 12px 12px 14px;
  z-index: 2;
  width: calc(100% - 24px);
  height: calc(100% - 26px);
  pointer-events: none;
}

.fits-histogram-area,
.fits-histogram-line {
  vector-effect: non-scaling-stroke;
}

.fits-histogram-area {
  stroke: none;
}

.fits-histogram-line {
  fill: none;
  stroke-width: 1.4;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.fits-histogram-curve--mono .fits-histogram-area {
  fill: rgba(218, 224, 236, 0.68);
}

.fits-histogram-curve--mono .fits-histogram-line {
  stroke: rgba(255, 255, 255, 0.92);
}

.fits-histogram--inverted .fits-histogram-curve--mono .fits-histogram-area {
  fill: rgba(238, 238, 238, 0.52);
}

.fits-histogram-curve--channel {
  mix-blend-mode: screen;
  opacity: 0.24;
  transition: opacity 0.15s ease;
}

.fits-histogram-curve--channel.fits-histogram-curve--active {
  z-index: 3;
  opacity: 0.86;
}

.fits-histogram-curve--red .fits-histogram-area {
  fill: rgba(255, 78, 78, 0.48);
}

.fits-histogram-curve--red .fits-histogram-line {
  stroke: rgba(255, 128, 128, 0.9);
}

.fits-histogram-curve--green .fits-histogram-area {
  fill: rgba(58, 216, 92, 0.48);
}

.fits-histogram-curve--green .fits-histogram-line {
  stroke: rgba(128, 255, 170, 0.9);
}

.fits-histogram-curve--blue .fits-histogram-area {
  fill: rgba(72, 118, 255, 0.48);
}

.fits-histogram-curve--blue .fits-histogram-line {
  stroke: rgba(132, 172, 255, 0.9);
}

.fits-histogram-axis {
  position: relative;
  height: 24px;
  margin: 0 12px;
  color: var(--astro-muted);
  font-size: 12px;
}

.fits-histogram-axis::before {
  content: "";
  position: absolute;
  top: 3px;
  left: 0;
  right: 0;
  height: 1px;
  background: rgba(190, 202, 232, 0.28);
}

.fits-histogram-axis span {
  position: absolute;
  top: 7px;
  transform: translateX(-50%);
  white-space: nowrap;
}

.fits-histogram-axis span:first-child {
  transform: translateX(0);
}

.fits-histogram-axis span:last-child {
  transform: translateX(-100%);
}

.fits-histogram-controls {
  position: relative;
  height: 28px;
  margin: 2px 12px 0;
  touch-action: none;
  user-select: none;
}

.fits-histogram-handle {
  position: absolute;
  top: 2px;
  width: 0;
  height: 0;
  padding: 0;
  border: 0;
  border-right: 10px solid transparent;
  border-bottom: 16px solid #cfd6e6;
  border-left: 10px solid transparent;
  background: transparent;
  filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.45));
  transform: translateX(-50%);
  cursor: ew-resize;
}

.fits-histogram-handle::after {
  content: "";
  position: absolute;
  top: 3px;
  left: -6px;
  width: 12px;
  height: 10px;
  background: rgba(255, 255, 255, 0.2);
  clip-path: polygon(50% 0, 100% 100%, 0 100%);
}

.fits-histogram-handle--black {
  border-bottom-color: #8ea7ff;
}

.fits-histogram-handle--midtone {
  top: 0;
  border-right-width: 9px;
  border-bottom-width: 15px;
  border-left-width: 9px;
  border-bottom-color: #d3b8e6;
}

.fits-histogram-handle--white {
  border-bottom-color: #f0f4ff;
}

.fits-histogram-marker--red {
  background: rgba(255, 103, 103, 0.95);
}

.fits-histogram-marker--green {
  background: rgba(103, 235, 145, 0.95);
}

.fits-histogram-marker--blue {
  background: rgba(113, 153, 255, 0.95);
}

.fits-histogram-handle--red {
  border-bottom-color: #ff6767;
}

.fits-histogram-handle--green {
  border-bottom-color: #67eb91;
}

.fits-histogram-handle--blue {
  border-bottom-color: #7199ff;
}

.fits-histogram-handle:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: 8px;
}

.fits-table {
  background: transparent;
}

.fits-header-table {
  max-height: 560px;
  overflow: auto;
  display: block;
}

.fits-keyword {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-weight: 700;
}

@media (max-width: 900px) {
  .fits-toolbar,
  .fits-controls,
  .fits-pixel-controls,
  .fits-sliders,
  .fits-zoom-controls {
    grid-template-columns: 1fr;
  }

  .fits-preview-frame {
    height: min(68vh, 560px);
    min-height: 320px;
  }
}
</style>
