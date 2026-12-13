<!--ASTROLoger\frontend\src\views\SessionView.vue-->

<template>
  <v-container v-if="session" fluid class="session-detail-view">
    <v-row>
      <v-col cols="12" md="8" offset-md="2">
        <v-card class="session-detail-card">
          <v-card-title class="text-h5 d-flex justify-space-between align-center">
            <span>{{ session.title }}</span>
            <v-btn
              icon
              variant="text"
              :color="session.is_favorite ? 'yellow-darken-4' : ''"
              @click.stop="toggleFavorite(session.id)"
            >
              <v-icon>{{ session.is_favorite ? 'mdi-star' : 'mdi-star-outline' }}</v-icon>
            </v-btn>
          </v-card-title>
          <v-card-subtitle>
            {{ $t('session.created') }}: {{ formatDateTime(session.created_at) }}
          </v-card-subtitle>
          <v-divider></v-divider>
          <v-card-text>
            <!-- Два независимых столбца: высота правого не сдвигает блоки левого. -->
            <v-row align="stretch">
              <v-col cols="12" sm="6" class="session-column">
                <v-list density="compact">
                  <v-list-item>
                    <template v-slot:prepend>
                      <v-icon>mdi-target</v-icon>
                    </template>
                    <v-list-item-title>{{ $t('session.objectName') }}</v-list-item-title>
                    <v-list-item-subtitle>{{ session.object_name || '—' }}</v-list-item-subtitle>
                  </v-list-item>

                  <v-list-item v-if="session.ra || session.dec">
                    <template v-slot:prepend>
                      <v-icon>mdi-crosshairs</v-icon>
                    </template>
                    <v-list-item-title>RA / Dec</v-list-item-title>
                    <v-list-item-subtitle>{{ session.ra || '—' }} / {{ session.dec || '—' }}</v-list-item-subtitle>
                  </v-list-item>

                  <v-list-item>
                    <template v-slot:prepend>
                      <v-icon>mdi-map-marker</v-icon>
                    </template>
                    <v-list-item-title>{{ $t('session.location') }}</v-list-item-title>
                    <v-list-item-subtitle>
                      <span v-if="session.latitude && session.longitude">
                        {{ session.latitude }},{{ session.longitude }}
                      </span>
                    </v-list-item-subtitle>
                  </v-list-item>

                  <v-list-item v-if="session.elevation">
                    <template v-slot:prepend>
                      <v-icon>mdi-elevation-rise</v-icon>
                    </template>
                    <v-list-item-title>{{ $t('session.elevation') }}</v-list-item-title>
                    <v-list-item-subtitle>{{ session.elevation }} {{ $t('session.metersShort') }}</v-list-item-subtitle>
                  </v-list-item>
                </v-list>

                <v-divider></v-divider>

                <!-- Погода и видимость -->
                <section class="session-section">
                  <div class="text-subtitle-1 font-weight-medium mb-2">{{ $t('session.weather') }}</div>
                  <v-chip-group>
                    <v-chip v-if="session.weather_temp !== null">{{ session.weather_temp }} °C</v-chip>
                    <v-chip v-if="session.weather_humidity !== null">{{ session.weather_humidity }} %</v-chip>
                    <v-chip v-if="session.weather_clouds">{{ $t(`weather.${session.weather_clouds}`) }}</v-chip>
                    <v-chip v-if="session.seeing">{{ $t(`seeing.${session.seeing}`) }}</v-chip>
                  </v-chip-group>
                </section>

                <v-divider></v-divider>

                <section v-if="session.moon_phase" class="session-section">
                  <div class="text-subtitle-1 font-weight-medium mb-2">
                    <v-icon left>{{ moonPhaseIcon }}</v-icon>
                    {{ $t('moon_phase.phase') }}
                  </div>
                  <v-chip-group>
                    <v-chip>{{ $t(`moon_phase.${session.moon_phase.phase_key}`) }}</v-chip>
                    <v-chip>{{ $t('moon_phase.illumination') }}: {{ (session.moon_phase.illumination * 100).toFixed(1) }}%</v-chip>
                  </v-chip-group>
                </section>

                <v-divider></v-divider>

                <!-- Оптическая схема и оборудование -->
                <section class="session-section">
                  <div class="text-subtitle-1 font-weight-medium mb-2">{{ $t('session.opticalTrain') }}</div>
                  <div v-if="session.train">
                    <strong>{{ session.train.name }}</strong>
                    <div v-if="session.train.equipment && session.train.equipment.length">
                      <span class="text-caption">({{ session.train.equipment.map(e => e.name).join(', ') }})</span>
                    </div>
                  </div>
                  <div v-else>—</div>
                </section>

                <section v-if="session.equipment && session.equipment.length" class="session-section">
                  <div class="text-subtitle-1 font-weight-medium mb-2">{{ $t('session.additionalEquipment') }}</div>
                  <v-chip-group>
                    <v-chip v-for="eq in session.equipment" :key="eq.id">{{ eq.name }}</v-chip>
                  </v-chip-group>
                </section>
              </v-col>

              <v-col cols="12" sm="6" class="session-column">
                <v-list density="compact">
                  <v-list-item>
                    <template v-slot:prepend>
                      <v-icon>mdi-clock-outline</v-icon>
                    </template>
                    <v-list-item-title>{{ $t('session.start') }}</v-list-item-title>
                    <v-list-item-subtitle>{{ formatDateTime(session.start_time) || '—' }}</v-list-item-subtitle>
                  </v-list-item>

                  <v-list-item>
                    <template v-slot:prepend>
                      <v-icon>mdi-clock-end</v-icon>
                    </template>
                    <v-list-item-title>{{ $t('session.end') }}</v-list-item-title>
                    <v-list-item-subtitle>{{ formatDateTime(session.end_time) || '—' }}</v-list-item-subtitle>
                  </v-list-item>

                  <v-list-item>
                    <template v-slot:prepend>
                      <v-icon>mdi-timer-sand</v-icon>
                    </template>
                    <v-list-item-title>{{ $t('session.exposures') }}</v-list-item-title>
                    <div>
                      <div v-if="session.exposures && session.exposures.length">
                        <div class="text-caption">
                          <span v-for="(exp, idx) in session.exposures" :key="idx">
                            {{ exp.frame_count }} × {{ exp.exposure }} {{ $t('session.secondsShort') }}<span v-if="exp.filter"> ({{ $t('session.filter') }}: {{ exp.filter }})</span><span v-if="exp.gain !== null && exp.gain !== undefined"> (Gain: {{ exp.gain }})</span><span v-if="exp.temperature !== null && exp.temperature !== undefined"> ({{ $t('session.tempShort') }}: {{ exp.temperature }}°C)</span><span v-if="idx < session.exposures.length - 1">, </span>
                            <br>
                          </span>
                        </div>
                        <div class="mt-2 text-caption">
                          <strong>{{ $t('session.totalFrames') }}:</strong> {{ session.exposures.reduce((s, e) => s + e.frame_count, 0) }}, <br>
                          <strong>{{ $t('session.totalExposure') }}:</strong> {{ session.exposures.reduce((s, e) => s + e.frame_count * e.exposure, 0) }} {{ $t('session.secondsShort') }}
                        </div>
                      </div>
                      <span v-else>—</span>
                    </div>
                  </v-list-item>

                </v-list>

                <section class="session-section source-folder-section">
                  <div class="text-subtitle-1 font-weight-medium mb-2">{{ $t('session.sourceFolder') }}</div>
                  <div class="source-folder-display">
                    <div class="source-folder-path" :title="session.source_folder_path || ''">
                      <v-icon icon="mdi-folder-outline" size="20" />
                      <span>{{ session.source_folder_path || '—' }}</span>
                    </div>
                    <v-btn
                      icon="mdi-folder-open-outline"
                      color="primary"
                      variant="tonal"
                      class="source-folder-open-btn"
                      :disabled="!session.source_folder_path"
                      :loading="openingSourceFolder"
                      :title="$t('session.openSourceFolder')"
                      :aria-label="$t('session.openSourceFolder')"
                      @click="openSourceFolder"
                    />
                  </div>
                </section>
              </v-col>
            </v-row>

            <template v-if="hasNotes">
              <v-divider></v-divider>

              <v-row>
                <v-col cols="12">
                  <div class="text-subtitle-1 font-weight-medium mb-2">{{ $t('session.notes') }}</div>
                  <div class="notes-content" v-html="sanitizedNotes"></div>
                </v-col>
              </v-row>
            </template>

            <v-divider></v-divider>

            <!-- Фото: крупное и карусель -->

<!-- Фото: крупное и карусель -->
            <v-row>
              <v-col cols="12">
                <div class="text-subtitle-1 font-weight-medium mb-2">{{ $t('session.photos') }}</div>
                <div v-if="session.photos && session.photos.length" class="photo-gallery">
                  <div class="main-photo-frame mb-4">
                    <v-img
                      :src="currentPhotoUrl"
                      aspect-ratio="16/9"
                      class="main-photo"
                      cover
                      @click="openPhotoViewer"
                    />
                    <v-tooltip v-if="currentPhoto" location="left">
                      <template #activator="{ props: tooltipProps }">
                        <v-btn
                          v-bind="tooltipProps"
                          icon
                          class="main-photo-map-preview-btn"
                          :aria-label="$t('photo_viewer.use_as_map_preview')"
                          :color="currentPhoto.use_as_map_preview ? 'primary' : undefined"
                          :loading="mapPreviewLoading"
                          @click.stop="toggleSelectedPhotoMapPreview"
                        >
                          <v-icon>{{ mapPreviewIcon }}</v-icon>
                        </v-btn>
                      </template>
                      <span>{{ $t('photo_viewer.use_as_map_preview') }}</span>
                    </v-tooltip>
                  </div>
                  <v-slide-group v-model="selectedPhotoIndex" show-arrows>
                    <v-slide-group-item
                      v-for="(photo, idx) in session.photos"
                      :key="photo.id"
                      v-slot="{ isSelected }"
                    >
                      <v-card
                        :color="isSelected ? 'primary' : undefined"
                        class="ma-2"
                        width="100"
                        @click="selectPhoto(idx)"
                      >
                        <v-img :src="photo.preview_url || photo.original_url" height="80" cover />
                      </v-card>
                    </v-slide-group-item>
                  </v-slide-group>
                </div>
                <div v-else class="text-center text-grey">{{ $t('session.noPhotos') }}</div>
              </v-col>
            </v-row>

            <PhotoViewer
              v-model="photoViewerVisible"
              :photos="session.photos || []"
              :initial-index="selectedPhotoIndex"
              @map-preview-updated="handleMapPreviewUpdated"
            />
          </v-card-text>

          <v-card-actions>
            <div class="session-footer-actions">
              <div class="session-footer-actions-left">
                <v-btn @click="$router.push('/sessions')">{{ $t('common.back') }}</v-btn>
                <v-btn color="primary" class="ml-2" @click="editSession">{{ $t('common.edit') }}</v-btn>
                <v-btn color="error" class="ml-2" @click="deleteSession">{{ $t('common.delete') }}</v-btn>
              </div>

              <div class="session-footer-actions-center">
                <v-menu location="top center" offset="8">
                  <template #activator="{ props: menuProps }">
                    <v-btn
                      v-bind="menuProps"
                      color="primary"
                      variant="tonal"
                      prepend-icon="mdi-file-document-multiple-outline"
                      append-icon="mdi-chevron-down"
                      class="session-logs-menu-btn"
                    >
                      {{ $t('session.viewLogs') }}
                    </v-btn>
                  </template>

                  <v-card
                    :class="[
                      'session-logs-menu',
                      themeStore.activeTheme === 'dark'
                        ? 'session-logs-menu--dark'
                        : 'session-logs-menu--light'
                    ]"
                    elevation="0"
                  >
                    <v-btn
                      variant="text"
                      prepend-icon="mdi-chart-line"
                      class="session-logs-menu__item"
                      @click="openGuidingDialog"
                    >
                      {{ $t('session.guidingView') }}
                      <span class="session-guiding-view-btn__beta">beta</span>
                    </v-btn>
                  </v-card>
                </v-menu>
              </div>

              <div class="session-footer-actions-right">
                <v-btn
                  icon
                  variant="text"
                  class="ml-1"
                  @click="scrollToTop"
                  :title="$t('common.scrollTop')"
                >
                  <v-icon>mdi-chevron-up</v-icon>
                </v-btn>
                <v-btn
                  v-if="hasPrev"
                  icon
                  variant="text"
                  @click="goToPrev"
                  :title="$t('session.previousSession')"
                >
                  <v-icon>mdi-chevron-left</v-icon>
                </v-btn>
                <v-btn
                  v-if="hasNext"
                  icon
                  variant="text"
                  class="ml-1"
                  @click="goToNext"
                  :title="$t('session.nextSession')"
                >
                  <v-icon>mdi-chevron-right</v-icon>
                </v-btn>
              </div>
            </div>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>

    <ConfirmDeleteDialog
      v-model="confirmDelete"
      :title="$t('session.confirmDelete')"
      :confirm="$t('common.delete')"
      @confirm="confirmDeleteSession"
    />

    <v-dialog v-model="guidingDialogVisible" width="1200" max-width="95vw" persistent>
      <v-card class="session-form-card session-detail-surface-card">
        <v-card-title class="session-form-title">
          {{ $t('session.guidingView') }}
        </v-card-title>
        <v-card-text class="pa-6 guiding-dialog-content">
          <div class="guiding-log-toolbar">
            <Select
              v-model="selectedGuideLogFilename"
              :items="guideLogOptions"
              :label="$t('guiding.logFile')"
              density="compact"
              hide-details
              :loading="guidingLoading"
              :disabled="guidingLoading || !guideLogOptions.length"
              @update:model-value="loadGuidingAnalysis"
            />
            <v-btn
              color="primary"
              variant="tonal"
              prepend-icon="mdi-file-eye-outline"
              class="guiding-open-log-btn"
              :disabled="guidingLoading || !selectedGuideLogFilename"
              :loading="openingGuideLog"
              @click="openSelectedGuideLog"
            >
              {{ $t('guiding.openFile') }}
            </v-btn>
          </div>

          <v-progress-linear v-if="guidingLoading" indeterminate color="primary" class="mb-4" />

          <v-alert
            v-else-if="guidingError"
            type="error"
            variant="tonal"
            class="mb-4"
          >
            {{ guidingError }}
          </v-alert>

          <v-alert
            v-else-if="!guidingAnalysis?.log"
            type="info"
            variant="tonal"
            class="mb-4"
          >
            {{ $t('guiding.noLogs') }}
          </v-alert>

          <template v-else>
            <div class="guiding-stats-grid">
              <template
                v-for="item in guidingStatsCards"
                :key="item.title"
              >
                <Hover
                  v-if="item.tooltip"
                  :text="item.tooltip"
                  location="bottom"
                  block
                >
                  <CardType1
                    :title="item.title"
                    :description="item.description"
                    :icon="item.icon"
                  />
                </Hover>
                <CardType1
                  v-else
                  :title="item.title"
                  :description="item.description"
                  :icon="item.icon"
                />
              </template>
            </div>

            <section class="guiding-panel guiding-loss-panel guiding-loss-panel--wide">
              <h3>{{ $t('guiding.starLossTimeline') }}</h3>
              <div class="guiding-loss-list" :class="guidingLossListClass">
                <div
                  v-for="event in guidingLossEvents"
                  :key="`${event.time_label}-${event.reason}`"
                  class="guiding-loss-event"
                >
                  <div>
                    <strong>{{ event.time_label }}</strong>
                    <span>{{ event.reason }}</span>
                  </div>
                  <small>{{ event.frames }} {{ $t('guiding.frames') }}</small>
                </div>
              </div>
            </section>

            <section class="guiding-panel guiding-error-panel">
              <h3>{{ $t('guiding.errors') }}</h3>
              <div ref="guidingChartsElement" class="guiding-section-charts">
                <div
                  v-for="chart in guidingSectionCharts"
                  :key="chart.id"
                  class="guiding-section-chart"
                >
                  <div class="guiding-section-chart__title">
                    {{ chart.title }}<template v-if="chart.endTitle"> — {{ chart.endTitle }}</template>
                    <span class="guiding-section-chart__summary">{{ chart.summary }}</span>
                    <v-btn
                      v-if="chart.zoomed"
                      size="x-small"
                      variant="tonal"
                      color="primary"
                      class="guiding-section-chart__reset"
                      @click="resetGuidingZoom(chart.id)"
                    >
                      {{ $t('guiding.zoomReset') }}
                    </v-btn>
                  </div>
                  <div class="guiding-chart-frame">
                    <svg
                      class="guiding-chart-fixed-axis"
                      :viewBox="`0 0 ${chart.layout.leftX} 460`"
                      :style="{ width: `${chart.layout.leftX}px` }"
                    >
                      <line :x1="chart.layout.leftX - 0.5" y1="18" :x2="chart.layout.leftX - 0.5" y2="170" class="guiding-chart-axis" />
                      <g class="guiding-series-legend">
                        <g
                          class="guiding-series-toggle"
                          :class="{ 'guiding-series-toggle--disabled': !showGuidingRa }"
                          role="checkbox"
                          tabindex="0"
                          :aria-checked="showGuidingRa"
                          aria-label="RA"
                          @click="toggleGuidingSeries('ra')"
                          @keydown.enter.prevent="toggleGuidingSeries('ra')"
                          @keydown.space.prevent="toggleGuidingSeries('ra')"
                        >
                          <rect x="12" y="71" width="13" height="13" rx="3" class="guiding-series-checkbox" />
                          <path v-if="showGuidingRa" d="M15 77.5 L18 80.5 L23 74.5" class="guiding-series-check" />
                          <text x="32" y="78" class="guiding-chart-label guiding-chart-label--compact guiding-chart-label--middle">RA</text>
                          <line x1="58" y1="78" x2="76" y2="78" class="guiding-series-legend-line guiding-series-legend-line--ra" />
                        </g>
                        <g
                          class="guiding-series-toggle"
                          :class="{ 'guiding-series-toggle--disabled': !showGuidingDec }"
                          role="checkbox"
                          tabindex="0"
                          :aria-checked="showGuidingDec"
                          aria-label="DEC"
                          @click="toggleGuidingSeries('dec')"
                          @keydown.enter.prevent="toggleGuidingSeries('dec')"
                          @keydown.space.prevent="toggleGuidingSeries('dec')"
                        >
                          <rect x="12" y="103" width="13" height="13" rx="3" class="guiding-series-checkbox" />
                          <path v-if="showGuidingDec" d="M15 109.5 L18 112.5 L23 106.5" class="guiding-series-check" />
                          <text x="32" y="110" class="guiding-chart-label guiding-chart-label--compact guiding-chart-label--middle">DEC</text>
                          <line x1="68" y1="110" x2="86" y2="110" class="guiding-series-legend-line guiding-series-legend-line--dec" />
                        </g>
                      </g>
                      <text x="12" y="212" class="guiding-chart-label guiding-chart-label--compact guiding-chart-label--middle">DROP</text>
                      <text x="24" y="320" class="guiding-chart-label guiding-chart-label--compact guiding-chart-label--middle">ms</text>

                      <text
                        v-for="label in chart.errorYAxisLabels"
                        :key="label.text"
                        :x="chart.layout.leftX - 8"
                        :y="label.y"
                        text-anchor="end"
                        class="guiding-chart-scale"
                      >
                        {{ label.text }}
                      </text>
                      <text
                        v-for="label in chart.pulseYAxisLabels"
                        :key="label.text"
                        :x="chart.layout.leftX - 8"
                        :y="label.y"
                        text-anchor="end"
                        class="guiding-chart-scale"
                      >
                        {{ label.text }}
                      </text>
                    </svg>
                    <div class="guiding-chart-wrap">
                <svg
                  class="guiding-error-chart"
                  :viewBox="`${chart.layout.leftX} 0 ${chart.layout.scrollWidth} 460`"
                  :style="{ width: `${chart.layout.scrollWidth}px` }"
                  role="img"
                  :aria-label="$t('guiding.errors')"
                >
                  <defs>
                    <clipPath :id="`guiding-error-clip-${chart.id}`">
                      <rect :x="chart.layout.leftX" y="18" :width="chart.layout.plotWidth" height="152" />
                    </clipPath>
                    <clipPath :id="`guiding-drop-clip-${chart.id}`">
                      <rect :x="chart.layout.leftX" y="188" :width="chart.layout.plotWidth" height="44" />
                    </clipPath>
                    <clipPath :id="`guiding-pulse-clip-${chart.id}`">
                      <rect :x="chart.layout.leftX" y="270" :width="chart.layout.plotWidth" height="100" />
                    </clipPath>
                  </defs>

                  <line :x1="chart.layout.leftX" y1="94" :x2="chart.layout.rightX" y2="94" class="guiding-chart-zero" />
                  <line :x1="chart.layout.leftX" y1="170" :x2="chart.layout.rightX" y2="170" class="guiding-chart-axis" />
                  <line :x1="chart.layout.leftX" y1="212" :x2="chart.layout.rightX" y2="212" class="guiding-chart-zero" />
                  <line :x1="chart.layout.leftX" y1="320" :x2="chart.layout.rightX" y2="320" class="guiding-chart-zero" />

                  <g :clip-path="`url(#guiding-drop-clip-${chart.id})`">
                    <circle
                      v-for="(drop, index) in chart.dropPoints"
                      :key="index"
                      :cx="drop.x"
                      :cy="drop.y"
                      r="4"
                      class="guiding-drop-point"
                    />
                  </g>

                  <g :clip-path="`url(#guiding-error-clip-${chart.id})`">
                    <path v-if="showGuidingRa" :d="chart.raPath" class="guiding-ra-line" />
                    <path v-if="showGuidingDec" :d="chart.decPath" class="guiding-dec-line" />
                  </g>

                  <g :clip-path="`url(#guiding-error-clip-${chart.id})`">
                    <line
                      v-for="(marker, index) in chart.ditherMarkers"
                      :key="index"
                      :x1="marker.x"
                      :x2="marker.x"
                      y1="18"
                      y2="170"
                      class="guiding-dither-marker"
                    />
                  </g>

                  <g :clip-path="`url(#guiding-pulse-clip-${chart.id})`">
                    <line
                      v-for="(pulse, index) in chart.pulseBars"
                      :key="index"
                      :x1="pulse.x"
                      :x2="pulse.x"
                      :y1="pulse.y1"
                      :y2="pulse.y2"
                      :class="pulse.className"
                    />
                  </g>

                  <rect
                    v-if="chart.zoomSelection"
                    :x="chart.zoomSelection.x"
                    y="18"
                    :width="chart.zoomSelection.width"
                    height="352"
                    class="guiding-zoom-selection"
                    pointer-events="none"
                  />

                  <g
                    v-if="chart.hover"
                    class="guiding-chart-hover"
                    pointer-events="none"
                  >
                    <line
                      :x1="chart.hover.x"
                      :x2="chart.hover.x"
                      y1="18"
                      y2="370"
                      class="guiding-hover-line"
                    />
                    <rect
                      :x="chart.hover.tooltipX"
                      y="28"
                      width="240"
                      :height="chart.hover.tooltipHeight"
                      rx="6"
                      class="guiding-hover-tooltip"
                    />
                    <text :x="chart.hover.tooltipX + 12" y="54" class="guiding-hover-text guiding-hover-text--strong">
                      {{ chart.hover.time }}
                    </text>
                    <text :x="chart.hover.tooltipX + 12" y="78" class="guiding-hover-text guiding-hover-text--strong">
                      {{ chart.hover.physicalTime }}
                    </text>
                    <text :x="chart.hover.tooltipX + 12" y="104" class="guiding-hover-text">
                      {{ chart.hover.line1 }}
                    </text>
                    <text :x="chart.hover.tooltipX + 12" y="128" class="guiding-hover-text">
                      {{ chart.hover.line2 }}
                    </text>
                    <text :x="chart.hover.tooltipX + 12" y="152" class="guiding-hover-text">
                      {{ chart.hover.line3 }}
                    </text>
                    <text :x="chart.hover.tooltipX + 12" y="176" class="guiding-hover-text">
                      {{ chart.hover.line4 }}
                    </text>
                    <text
                      v-if="chart.hover.line5"
                      :x="chart.hover.tooltipX + 12"
                      y="200"
                      class="guiding-hover-text guiding-hover-text--dither"
                    >
                      {{ chart.hover.line5 }}
                    </text>
                    <text
                      v-if="chart.hover.notice"
                      :x="chart.hover.tooltipX + 12"
                      :y="chart.hover.noticeY"
                      class="guiding-hover-text guiding-hover-text--notice"
                    >
                      {{ chart.hover.notice }}
                    </text>
                  </g>

                  <rect
                    :x="chart.layout.leftX"
                    y="18"
                    :width="chart.layout.plotWidth"
                    height="352"
                    class="guiding-chart-hitarea"
                    @pointerdown="startGuidingZoom($event, chart)"
                    @pointermove="handleGuidingPointerMove($event, chart)"
                    @pointerup="finishGuidingZoom($event, chart)"
                    @pointercancel="cancelGuidingZoom($event)"
                    @pointerleave="handleGuidingPointerLeave"
                  />
                </svg>
                    </div>
                  </div>
                </div>
              </div>
              <div class="guiding-legend">
                {{ $t('guiding.legend') }}
              </div>
            </section>

            <div class="guiding-detail-grid">
              <section ref="guidingMiniChartElement" class="guiding-panel">
                <div class="guiding-panel-heading">
                  <h3>{{ $t('guiding.snrMass') }}</h3>
                  <v-btn
                    v-if="guidingMiniZoomed"
                    size="x-small"
                    variant="tonal"
                    color="primary"
                    @click="resetGuidingMiniZoom"
                  >
                    {{ $t('guiding.zoomReset') }}
                  </v-btn>
                </div>
                <svg
                  class="guiding-mini-chart guiding-snr-mass-chart"
                  :viewBox="`0 0 ${guidingMiniChartWidth} 330`"
                  role="img"
                  :aria-label="$t('guiding.snrMass')"
                >
                  <defs>
                    <clipPath id="guiding-mini-chart-clip">
                      <rect x="54" y="20" :width="guidingMiniChartWidth - 74" height="296" />
                    </clipPath>
                  </defs>
                  <text x="0" y="62" class="guiding-mini-axis-label">{{ $t('guiding.snrAxis') }}</text>
                  <line x1="54" y1="96" :x2="guidingMiniChartWidth - 20" y2="96" class="guiding-chart-axis" />

                  <text x="0" y="172" class="guiding-mini-axis-label">{{ $t('guiding.massAxis') }}</text>
                  <line x1="54" y1="206" :x2="guidingMiniChartWidth - 20" y2="206" class="guiding-chart-axis" />

                  <text x="0" y="282" class="guiding-mini-axis-label">{{ $t('guiding.dropAxis') }}</text>
                  <line x1="54" y1="316" :x2="guidingMiniChartWidth - 20" y2="316" class="guiding-chart-axis" />
                  <g clip-path="url(#guiding-mini-chart-clip)">
                    <path :d="guidingSnrPath" class="guiding-snr-line" />
                    <path :d="guidingMassPath" class="guiding-mass-line" />
                    <circle
                      v-for="point in guidingLowSnrPoints"
                      :key="`${point.x}-${point.y}`"
                      :cx="point.x"
                      :cy="point.y"
                      r="3.5"
                      class="guiding-low-snr-point"
                    />
                  </g>
                  <rect
                    v-if="guidingMiniZoomSelection"
                    :x="guidingMiniZoomSelection.x"
                    y="20"
                    :width="guidingMiniZoomSelection.width"
                    height="296"
                    class="guiding-zoom-selection"
                    pointer-events="none"
                  />
                  <g
                    v-if="guidingMiniHover"
                    class="guiding-chart-hover"
                    pointer-events="none"
                  >
                    <line
                      :x1="guidingMiniHover.x"
                      :x2="guidingMiniHover.x"
                      y1="20"
                      y2="316"
                      class="guiding-hover-line guiding-hover-line--mini"
                    />
                    <rect
                      :x="guidingMiniHover.tooltipX"
                      y="34"
                      width="170"
                      :height="guidingMiniHover.notice ? 138 : 112"
                      rx="6"
                      class="guiding-hover-tooltip"
                    />
                    <text :x="guidingMiniHover.tooltipX + 12" y="60" class="guiding-hover-text guiding-hover-text--strong">
                      {{ guidingMiniHover.time }}
                    </text>
                    <text :x="guidingMiniHover.tooltipX + 12" y="84" class="guiding-hover-text">
                      {{ guidingMiniHover.snr }}
                    </text>
                    <text :x="guidingMiniHover.tooltipX + 12" y="108" class="guiding-hover-text">
                      {{ guidingMiniHover.mass }}
                    </text>
                    <text :x="guidingMiniHover.tooltipX + 12" y="132" class="guiding-hover-text">
                      {{ guidingMiniHover.drop }}
                    </text>
                    <text
                      v-if="guidingMiniHover.notice"
                      :x="guidingMiniHover.tooltipX + 12"
                      y="158"
                      class="guiding-hover-text guiding-hover-text--notice"
                    >
                      {{ guidingMiniHover.notice }}
                    </text>
                  </g>
                  <rect
                    x="54"
                    y="20"
                    :width="guidingMiniChartWidth - 74"
                    height="296"
                    class="guiding-chart-hitarea"
                    @pointerdown="startGuidingMiniZoom"
                    @pointermove="handleGuidingMiniPointerMove"
                    @pointerup="finishGuidingMiniZoom"
                    @pointercancel="cancelGuidingMiniZoom"
                    @pointerleave="handleGuidingMiniPointerLeave"
                  />
                </svg>
                <div class="guiding-legend">{{ $t('guiding.snrMassLegend') }}</div>
              </section>

              <section class="guiding-panel guiding-diagnostic-panel">
                <h3>{{ $t('guiding.diagnosticEvents') }}</h3>
                <div v-if="guidingDiagnosticEvents.length" class="guiding-diagnostic-table">
                  <div class="guiding-diagnostic-row guiding-diagnostic-row--head">
                    <span>{{ $t('guiding.diagnosticTime') }}</span>
                    <span>{{ $t('guiding.diagnosticType') }}</span>
                    <span>{{ $t('guiding.diagnosticDetails') }}</span>
                    <span>{{ $t('guiding.diagnosticImpact') }}</span>
                  </div>
                  <div
                    v-for="event in guidingDiagnosticEvents"
                    :key="`${event.time}-${event.details}`"
                    class="guiding-diagnostic-row"
                  >
                    <span>{{ event.time }}</span>
                    <span>{{ event.type }}</span>
                    <span>{{ event.details }}</span>
                    <span :class="event.impactClass">{{ event.impact }}</span>
                  </div>
                </div>
                <div v-else class="guiding-diagnostic-empty">
                  {{ $t('guiding.noDiagnosticEvents') }}
                </div>
              </section>

              <section class="guiding-panel guiding-dither-panel">
                <h3>{{ $t('guiding.ditherSettling') }}</h3>
                <div class="guiding-dither-chart-wrap">
                  <svg
                    class="guiding-mini-chart guiding-dither-chart"
                    :viewBox="`0 0 ${guidingSettlingChartWidth} 180`"
                    :style="{ width: `${guidingSettlingChartWidth}px` }"
                    role="img"
                    :aria-label="$t('guiding.ditherSettling')"
                  >
                    <line x1="34" y1="142" :x2="guidingSettlingChartWidth - 20" y2="142" class="guiding-chart-axis" />
                    <rect
                      v-for="bar in guidingSettlingBars"
                      :key="bar.index"
                      :x="bar.x"
                      :y="bar.y"
                      :width="bar.width"
                      :height="bar.height"
                      :class="bar.className"
                      rx="3"
                    />
                  </svg>
                </div>
                <div class="guiding-legend">{{ $t('guiding.ditherSettlingLegend') }}</div>
              </section>
            </div>
          </template>
        </v-card-text>
        <v-card-actions class="session-form-actions">
          <v-spacer></v-spacer>
          <v-btn class="session-form-cancel-btn" @click="guidingDialogVisible = false">
            {{ $t('common.cancel') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
    
  </v-container>
  <v-container v-else-if="loading">
    <v-progress-circular indeterminate></v-progress-circular>
  </v-container>
  <v-container v-else>
    <v-alert type="error">{{ $t('session.notFound') }}</v-alert>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted, watch, inject } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSessionStore } from '../stores/sessionStore'
import { useThemeStore } from '../stores/themeStore'
import { useI18n } from 'vue-i18n'
import DOMPurify from 'dompurify'
import axios from 'axios'
import PhotoViewer from '../components/PhotoViewer.vue'
import ConfirmDeleteDialog from '../components/elements/ConfirmDeleteDialog.vue'
import CardType1 from '../components/elements/CardType1.vue'
import Hover from '../components/elements/Hover.vue'
import Select from '../components/elements/Select.vue'

const route = useRoute()
const router = useRouter()
const sessionStore = useSessionStore()
const themeStore = useThemeStore()
const { t } = useI18n()
const showToast = inject('showToast')

const session = ref(null)
const loading = ref(true)
const confirmDelete = ref(false)
const selectedPhotoIndex = ref(0)
const openingSourceFolder = ref(false)
const mapPreviewLoading = ref(false)
const guidingDialogVisible = ref(false)
const guidingLoading = ref(false)
const guidingError = ref('')
const guideLogs = ref([])
const guidingAnalysis = ref(null)
const selectedGuideLogFilename = ref('')
const openingGuideLog = ref(false)
const guidingHover = ref(null)
const guidingZoomDomains = ref({})
const guidingZoomDrag = ref(null)
const guidingMiniHoverRow = ref(null)
const guidingMiniZoomDomain = ref(null)
const guidingMiniZoomDrag = ref(null)
const showGuidingRa = ref(true)
const showGuidingDec = ref(true)
const guidingChartsElement = ref(null)
const guidingChartViewportWidth = ref(0)
const guidingMiniChartElement = ref(null)
const guidingMiniChartViewportWidth = ref(420)
const GUIDING_SECTION_CHART_LEFT_X = 150
const GUIDING_SECTION_CHART_RIGHT_PADDING = 40
const guidingMiniChartWidth = computed(() => Math.max(420, guidingMiniChartViewportWidth.value))
const guidingMiniZoomed = computed(() => Boolean(guidingMiniZoomDomain.value))

const photoViewerVisible = ref(false)

const guidingStatsCards = computed(() => [
  {
    title: t('guiding.calibration'),
    icon: 'mdi-crosshairs-gps',
    tooltip: t('guiding.calibrationTooltip'),
    description: [
      `${formatMetric(guidingAnalysis.value?.calibration?.pixel_scale_arcsec_per_px)} "/px`,
      `RA ${formatMetric(guidingAnalysis.value?.calibration?.ra_rate_px_sec)} px/s`,
      `DEC ${formatMetric(guidingAnalysis.value?.calibration?.dec_rate_px_sec)} px/s`,
      `ortho ${formatMetric(guidingAnalysis.value?.calibration?.orthogonality_deg)}°`
    ].join('\n')
  },
  {
    title: 'RMS',
    icon: 'mdi-chart-bell-curve',
    tooltip: t('guiding.rmsTooltip'),
    description: [
      `RA ${formatMetric(guidingAnalysis.value?.rms?.ra_arcsec)}"`,
      `DEC ${formatMetric(guidingAnalysis.value?.rms?.dec_arcsec)}"`,
      `${t('guiding.total')} ${formatMetric(guidingAnalysis.value?.rms?.total_arcsec)}"`
    ].join('\n')
  },
  {
    title: t('guiding.star'),
    icon: 'mdi-star-four-points-outline',
    tooltip: t('guiding.starTooltip'),
    description: [
      `${t('guiding.snrAxis')} ${formatMetric(guidingAnalysis.value?.star?.snr_avg)}`,
      `${t('guiding.massAxis')} ${formatMetric(guidingAnalysis.value?.star?.mass_avg)}`,
      `${t('guiding.lowSnr')} ${formatMetric(guidingAnalysis.value?.star?.low_snr_percent)}%`
    ].join('\n')
  },
  {
    title: 'Dither',
    icon: 'mdi-vector-polyline',
    tooltip: t('guiding.ditherTooltip'),
    description: [
      `${formatMetric(guidingAnalysis.value?.dither?.events, 0)} ${t('guiding.events')}`,
      `settle ${formatMetric(guidingAnalysis.value?.dither?.settle_min_sec)}–${formatMetric(guidingAnalysis.value?.dither?.settle_max_sec)}${t('session.secondsShort')}`,
      `avg ${formatMetric(guidingAnalysis.value?.dither?.settle_avg_sec)}${t('session.secondsShort')}`
    ].join('\n')
  },
  {
    title: t('guiding.losses'),
    icon: 'mdi-alert-outline',
    tooltip: t('guiding.lossesTooltip'),
    description: [
      `${formatMetric(guidingAnalysis.value?.losses?.clusters, 0)} ${t('guiding.clustersShort')}`,
      `${formatMetric(guidingAnalysis.value?.losses?.frames, 0)}${t('guiding.framesShort')}`
    ].join('\n')
  }
])

const guideLogOptions = computed(() => guideLogs.value.map(log => ({
  title: log.filename,
  value: log.filename
})))

const guidingChartRows = computed(() => guidingAnalysis.value?.chart || [])
const guidingDropRows = computed(() => guidingAnalysis.value?.drops || [])
const guidingDitherMarkers = computed(() => guidingAnalysis.value?.dither?.markers || [])
const guidingLossEvents = computed(() => guidingAnalysis.value?.loss_events || [])
const guidingLossListClass = computed(() => (
  guidingLossEvents.value.length > 8 ? 'guiding-loss-list--four' : 'guiding-loss-list--three'
))
const guidingDiagnosticEvents = computed(() => guidingLossEvents.value.map(event => {
  const reason = event.reason || t('guiding.diagnosticUnknown')
  const critical = event.frames >= 60 || /no star|lost lock|star lost/i.test(reason)
  return {
    time: event.time_label,
    type: t('guiding.diagnosticStarLost'),
    details: `${reason}, ${event.frames} ${t('guiding.frames')}`,
    impact: critical ? t('guiding.impactCritical') : t('guiding.impactWarning'),
    impactClass: critical ? 'guiding-diagnostic-impact--critical' : 'guiding-diagnostic-impact--warning'
  }
}))

const guidingSectionCharts = computed(() => {
  const rows = guidingChartRows.value
  const drops = guidingDropRows.value
  if (!rows.length && !drops.length) return []
  const sectionMeta = guidingAnalysis.value?.sections || []
  const sectionGroups = new Map()

  sectionMeta.forEach(meta => {
    sectionGroups.set(meta.index, {
      id: meta.index,
      title: meta.label || `${meta.index + 1}`,
      endTitle: meta.end_label || '',
      displayRows: meta.rows || 0,
      dropRows: meta.loss_rows || 0,
      rows: [],
      drops: [],
      ditherEvents: []
    })
  })

  rows.forEach(row => {
    const sectionIndex = row.section_index ?? 0
    if (!sectionGroups.has(sectionIndex)) {
      const meta = sectionMeta.find(item => item.index === sectionIndex)
      sectionGroups.set(sectionIndex, {
        id: sectionIndex,
        title: meta?.label || row.section_label || `${sectionIndex + 1}`,
        endTitle: meta?.end_label || '',
        displayRows: meta?.rows || 0,
        dropRows: meta?.loss_rows || 0,
        rows: [],
        drops: [],
        ditherEvents: []
      })
    }
    sectionGroups.get(sectionIndex).rows.push(row)
  })

  drops.forEach(drop => {
    const sectionIndex = drop.section_index ?? 0
    if (!sectionGroups.has(sectionIndex)) {
      const meta = sectionMeta.find(item => item.index === sectionIndex)
      sectionGroups.set(sectionIndex, {
        id: sectionIndex,
        title: meta?.label || drop.section_label || `${sectionIndex + 1}`,
        endTitle: meta?.end_label || '',
        displayRows: meta?.rows || 0,
        dropRows: meta?.loss_rows || 0,
        rows: [],
        drops: [],
        ditherEvents: []
      })
    }
    sectionGroups.get(sectionIndex).drops.push(drop)
  })

  guidingDitherMarkers.value.forEach(marker => {
    const sectionIndex = marker.section_index ?? 0
    if (!sectionGroups.has(sectionIndex)) {
      const meta = sectionMeta.find(item => item.index === sectionIndex)
      sectionGroups.set(sectionIndex, {
        id: sectionIndex,
        title: meta?.label || marker.section_label || `${sectionIndex + 1}`,
        endTitle: meta?.end_label || '',
        displayRows: meta?.rows || 0,
        dropRows: meta?.loss_rows || 0,
        rows: [],
        drops: [],
        ditherEvents: []
      })
    }
    sectionGroups.get(sectionIndex).ditherEvents.push(marker)
  })

  return [...sectionGroups.values()]
    .sort((a, b) => a.id - b.id)
    .map(section => {
      const allTicks = [...section.rows, ...section.drops].sort((a, b) => guidingSectionTime(a) - guidingSectionTime(b))
      const fullDomain = guidingSectionDomain(allTicks, section.rows)
      const zoomDomain = guidingSectionZoomDomain(section.id, fullDomain)
      const zoomed = Boolean(zoomDomain)
      const domainRange = zoomDomain || fullDomain
      const visibleRows = zoomed ? guidingRowsInDomain(section.rows, domainRange) : section.rows
      const visibleDrops = zoomed ? guidingRowsInDomain(section.drops, domainRange) : section.drops
      const visibleDitherEvents = zoomed ? guidingRowsInDomain(section.ditherEvents, domainRange) : section.ditherEvents
      const lineRows = zoomed ? guidingRowsForLineDomain(section.rows, domainRange) : section.rows
      const allVisibleTicks = [...visibleRows, ...visibleDrops].sort((a, b) => guidingSectionTime(a) - guidingSectionTime(b))
      const domain = guidingSectionDomain(allVisibleTicks.length ? allVisibleTicks : allTicks, visibleRows.length ? visibleRows : section.rows, domainRange)
      const displayRows = section.displayRows || section.rows.length
      const dropRows = section.dropRows || section.drops.length
      const layout = guidingSectionLayout(domain, displayRows + dropRows, zoomed)
      return {
        ...section,
        displayRows,
        dropRows,
        allTicks,
        visibleTicks: allVisibleTicks.length ? allVisibleTicks : allTicks,
        summary: guidingSectionSummary({ ...section, displayRows, dropRows }),
        layout,
        domain,
        zoomed,
        zoomSelection: guidingZoomSelection(section.id, domain, layout),
        raPath: guidingSectionLinePath(lineRows, domain, layout, 'ra_arcsec'),
        decPath: guidingSectionLinePath(lineRows, domain, layout, 'dec_arcsec'),
        pulseBars: guidingSectionPulseBars(visibleRows, domain, layout),
        dropPoints: guidingSectionDropPoints(visibleDrops, domain, layout),
        ditherMarkers: guidingSectionDitherMarkers(visibleDitherEvents, domain, layout),
        xTicks: guidingSectionTicks(domain, layout),
        errorYAxisLabels: guidingSectionErrorYAxisLabels(domain),
        pulseYAxisLabels: guidingSectionPulseYAxisLabels(domain),
        hover: guidingSectionHover({ ...section, allTicks: allVisibleTicks.length ? allVisibleTicks : allTicks, ditherEvents: visibleDitherEvents, zoomed }, domain, layout)
      }
    })
})

const guidingChartDomain = computed(() => {
  const rows = guidingChartRows.value
  if (!rows.length) return { minTime: 0, maxTime: 1, maxError: 1, maxPulse: 1 }
  const minTime = rows[0].time
  const maxTime = rows[rows.length - 1].time || minTime + 1
  const errorValues = [
    ...rows.map(row => Math.abs(row.ra_arcsec || 0)),
    ...rows.map(row => Math.abs(row.dec_arcsec || 0))
  ]
  const pulseValues = [
    ...rows.map(row => Math.abs(row.ra_pulse_ms || 0)),
    ...rows.map(row => Math.abs(row.dec_pulse_ms || 0))
  ]
  const maxError = Math.max(
    0.5,
    percentile(errorValues, 0.98)
  )
  const maxPulse = Math.max(
    100,
    percentile(pulseValues, 0.98)
  )
  return { minTime, maxTime, maxError, maxPulse }
})

const guidingRaPath = computed(() => guidingLinePath('ra_arcsec'))
const guidingDecPath = computed(() => guidingLinePath('dec_arcsec'))
const guidingSnrPath = computed(() => guidingMiniLinePath('snr', guidingSnrDomain.value, 32, 96))
const guidingMassPath = computed(() => guidingMiniLinePath('star_mass', guidingMassDomain.value, 142, 206))

const guidingPulseBars = computed(() => {
  const rows = guidingChartRows.value.filter(row => row.ra_pulse_ms || row.dec_pulse_ms)
  const step = Math.max(1, Math.ceil(rows.length / 420))
  return rows.filter((_, index) => index % step === 0).flatMap(row => {
    const bars = []
    const x = guidingChartX(row.time)
    if (showGuidingRa.value && row.ra_pulse_ms) {
      bars.push({
        x: x - 2,
        y1: 250,
        y2: guidingPulseY(row.ra_pulse_ms),
        className: 'guiding-ra-pulse'
      })
    }
    if (showGuidingDec.value && row.dec_pulse_ms) {
      bars.push({
        x: x + 2,
        y1: 250,
        y2: guidingPulseY(row.dec_pulse_ms),
        className: 'guiding-dec-pulse'
      })
    }
    return bars
  })
})

const guidingChartTicks = computed(() => {
  const { minTime, maxTime } = guidingChartDomain.value
  return [0, 0.25, 0.5, 0.75, 1].map((position, index) => {
    const seconds = minTime + (maxTime - minTime) * position
    return {
      x: 92 + 4068 * position,
      anchor: index === 0 ? 'start' : index === 4 ? 'end' : 'middle',
      label: formatElapsedTime(seconds)
    }
  })
})

const guidingErrorYAxisLabels = computed(() => {
  const { maxError } = guidingChartDomain.value
  return [
    { y: 24, text: `+${formatMetric(maxError, 1)}"` },
    { y: 99, text: '0"' },
    { y: 168, text: `-${formatMetric(maxError, 1)}"` }
  ]
})

const guidingPulseYAxisLabels = computed(() => {
  const { maxPulse } = guidingChartDomain.value
  return [
    { y: 206, text: `+${formatMetric(maxPulse, 0)}` },
    { y: 255, text: '0' },
    { y: 298, text: `-${formatMetric(maxPulse, 0)}` }
  ]
})

const guidingMiniDomain = computed(() => {
  const fullDomain = guidingChartDomain.value
  const zoomDomain = guidingMiniZoomDomain.value
  if (!zoomDomain) return fullDomain
  const minTime = clamp(zoomDomain.minTime, fullDomain.minTime, fullDomain.maxTime)
  const maxTime = clamp(zoomDomain.maxTime, fullDomain.minTime, fullDomain.maxTime)
  return maxTime - minTime > 0.5 ? { ...fullDomain, minTime, maxTime } : fullDomain
})

const guidingMiniRows = computed(() => (
  guidingMiniZoomed.value
    ? guidingRowsInDomain(guidingChartRows.value, guidingMiniDomain.value)
    : guidingChartRows.value
))

const guidingMiniLineRows = computed(() => (
  guidingMiniZoomed.value
    ? guidingRowsForLineDomain(guidingChartRows.value, guidingMiniDomain.value)
    : guidingChartRows.value
))

const guidingSnrDomain = computed(() => valueDomain(guidingMiniRows.value.map(row => row.snr)))
const guidingMassDomain = computed(() => valueDomain(guidingMiniRows.value.map(row => row.star_mass)))

const guidingLowSnrPoints = computed(() => guidingMiniRows.value
  .filter(row => row.snr !== null && row.snr !== undefined && row.snr < 10)
  .map(row => ({
    x: guidingMiniX(row.time),
    y: guidingMiniY(row.snr, guidingSnrDomain.value, 252, 316)
  }))
)

const guidingMiniHover = computed(() => {
  const row = guidingMiniHoverRow.value
  if (!row) return null
  const x = guidingMiniX(row.time)
  const tooltipX = x > guidingMiniChartWidth.value - 200 ? x - 184 : x + 14
  const snr = row.snr !== null && row.snr !== undefined ? Number(row.snr) : null
  return {
    x,
    tooltipX,
    time: row.physical_time_label || formatElapsedTime(row.time),
    snr: `${t('guiding.snrAxis')} ${formatMetric(row.snr, 2)}`,
    mass: `${t('guiding.massAxis')} ${formatMetric(row.star_mass, 0)}`,
    drop: snr !== null && snr < 10 ? t('guiding.snrDrop') : `${t('guiding.dropAxis')} —`,
    notice: guidingMiniZoomed.value ? t('guiding.zoomNotice') : ''
  }
})

const guidingMiniZoomSelection = computed(() => {
  const drag = guidingMiniZoomDrag.value
  if (!drag) return null
  const startX = guidingMiniX(drag.startTime)
  const currentX = guidingMiniX(drag.currentTime)
  const x = clamp(Math.min(startX, currentX), 54, guidingMiniChartWidth.value - 20)
  const rightX = clamp(Math.max(startX, currentX), 54, guidingMiniChartWidth.value - 20)
  return {
    x,
    width: Math.max(0, rightX - x)
  }
})

const guidingSettlingChartWidth = computed(() => {
  const values = guidingAnalysis.value?.dither?.settling || []
  if (!values.length) return 420
  return Math.max(420, 54 + values.length * 32 + 20)
})

const guidingSettlingBars = computed(() => {
  const values = guidingAnalysis.value?.dither?.settling || []
  if (!values.length) return []
  const maxValue = Math.max(1, ...values)
  const gap = 8
  const width = 24
  return values.map((value, index) => {
    const height = Math.max(4, (value / maxValue) * 112)
    return {
      index,
      x: 54 + index * (width + gap),
      y: 142 - height,
      width,
      height,
      className: value > 10 ? 'guiding-settling-bar guiding-settling-bar--slow' : 'guiding-settling-bar'
    }
  })
})

const currentPhoto = computed(() => {
  return session.value?.photos?.[selectedPhotoIndex.value] || null
})

const currentPhotoUrl = computed(() => {
  const photo = currentPhoto.value
  if (!photo) return ''
  return photo.original_url || photo.preview_url || ''
})

const mapPreviewIcon = computed(() => {
  return themeStore.activeTheme === 'dark'
    ? 'mdi-map-check'
    : 'mdi-map-check-outline'
})

const sanitizedNotes = computed(() => {
  if (!session.value?.notes) return ''
  return DOMPurify.sanitize(session.value.notes, {
    ALLOWED_TAGS: ['b', 'strong', 'i', 'em', 'u', 's', 'p', 'br', 'ul', 'ol', 'li', 'a', 'h3', 'h4', 'pre', 'code', 'blockquote'],
    ALLOWED_ATTR: ['href', 'target', 'rel']
  })
})

const hasNotes = computed(() => sanitizedNotes.value
  .replace(/<[^>]*>/g, '')
  .replace(/&nbsp;|&#160;/gi, ' ')
  .trim().length > 0)


const allSessions = computed(() => {
  return [...sessionStore.items].sort((a, b) => {
    const dateA = a.start_time ? new Date(a.start_time) : new Date(a.created_at)
    const dateB = b.start_time ? new Date(b.start_time) : new Date(b.created_at)
    return dateB - dateA // новые сессии сверху (как в списке)
  })
})

const currentIndex = computed(() => {
  if (!session.value) return -1
  return allSessions.value.findIndex(s => s.id === session.value.id)
})

const hasPrev = computed(() => currentIndex.value > 0)
const hasNext = computed(() => currentIndex.value >= 0 && currentIndex.value < allSessions.value.length - 1)

function openPhotoViewer(index) {
  //selectedPhotoIndex.value = index
  photoViewerVisible.value = true
}

function selectPhoto(index) {
  selectedPhotoIndex.value = index
  //photoViewerVisible.value = true
}

function handleMapPreviewUpdated(payload) {
  if (!payload?.session_id || !Array.isArray(payload.photos)) return
  if (session.value?.id === payload.session_id) {
    session.value = { ...session.value, photos: payload.photos }
  }
  sessionStore.setSessionPhotos(payload.session_id, payload.photos)
}

async function toggleSelectedPhotoMapPreview() {
  if (!currentPhoto.value || mapPreviewLoading.value) return
  mapPreviewLoading.value = true
  try {
    const response = await axios.patch(`/api/v1/photos/${currentPhoto.value.id}/map-preview`)
    handleMapPreviewUpdated(response.data)
  } catch (error) {
    console.error('Failed to update map preview photo', error)
  } finally {
    mapPreviewLoading.value = false
  }
}

function scrollToTop() {
  window.scrollTo({
    top: 0,
    behavior: 'smooth'   // плавная прокрутка
  });
}

function goToPrev() {
  const idx = currentIndex.value
  if (idx > 0) {
    const prev = allSessions.value[idx - 1]
    if (prev) router.push(`/sessions/${prev.id}`)
  }
}

function goToNext() {
  const idx = currentIndex.value
  if (idx >= 0 && idx < allSessions.value.length - 1) {
    const next = allSessions.value[idx + 1]
    if (next) router.push(`/sessions/${next.id}`)
  }
}

function formatDateTime(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString()
}

async function toggleFavorite(id) {
  const success = await sessionStore.toggleFavorite(id)
  if (success) {
    showToast?.(t('favorites.updated'), 'success')
  } else {
    showToast?.(t('favorites.updateError'), 'error')
  }
}

async function openSourceFolder() {
  if (!session.value?.source_folder_path) return
  openingSourceFolder.value = true
  try {
    await axios.post('/api/v1/system/open-directory', { path: session.value.source_folder_path })
  } catch (error) {
    console.error('Open folder error:', error)
    showToast?.(t('session.sourceFolderOpenError'), 'error')
  } finally {
    openingSourceFolder.value = false
  }
}

async function openGuidingDialog() {
  guidingDialogVisible.value = true
  if (!guidingAnalysis.value && !guidingLoading.value) {
    await loadGuidingLogs()
  }
}

async function loadGuidingLogs() {
  if (!session.value?.id) return
  guidingLoading.value = true
  guidingError.value = ''
  try {
    const response = await axios.get(`/api/v1/guide-logs/session/${session.value.id}`)
    guideLogs.value = response.data || []
    selectedGuideLogFilename.value = guideLogs.value[0]?.filename || ''
    await loadGuidingAnalysis()
  } catch (error) {
    console.error('Failed to load guide logs', error)
    guidingError.value = t('guiding.loadError')
  } finally {
    guidingLoading.value = false
  }
}

async function loadGuidingAnalysis() {
  if (!session.value?.id) return
  guidingLoading.value = true
  guidingError.value = ''
  guidingZoomDomains.value = {}
  guidingZoomDrag.value = null
  guidingHover.value = null
  guidingMiniZoomDomain.value = null
  guidingMiniZoomDrag.value = null
  guidingMiniHoverRow.value = null
  try {
    const params = selectedGuideLogFilename.value
      ? { filename: selectedGuideLogFilename.value }
      : {}
    const response = await axios.get(`/api/v1/guide-logs/session/${session.value.id}/analysis`, { params })
    guidingAnalysis.value = response.data
  } catch (error) {
    console.error('Failed to analyze guide log', error)
    guidingError.value = t('guiding.analysisError')
  } finally {
    guidingLoading.value = false
  }
}

async function openSelectedGuideLog() {
  if (!session.value?.id || !selectedGuideLogFilename.value) return
  openingGuideLog.value = true
  try {
    await axios.post(`/api/v1/guide-logs/session/${session.value.id}/open`, null, {
      params: { filename: selectedGuideLogFilename.value }
    })
  } catch (error) {
    console.error('Failed to open guide log', error)
    showToast?.(t('guiding.openFileError'), 'error')
  } finally {
    openingGuideLog.value = false
  }
}

function formatMetric(value, digits = 2) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  return Number(value).toFixed(digits).replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, '')
}

function guidingSectionSummary(section) {
  const points = section.displayRows || section.rows.length
  const drops = section.dropRows || 0
  return `${points} точек · ${drops} DROP · ${points + drops} записей`
}

function guidingSectionDomain(ticks, rows = ticks, timeRange = null) {
  if (!ticks.length) return { minTime: 0, maxTime: 1, maxError: 1, normalError: 1, maxPulse: 100, normalPulse: 25 }
  const sectionTimes = ticks.map(row => guidingSectionTime(row))
  const minTime = timeRange?.minTime ?? Math.min(...sectionTimes)
  const maxTime = timeRange?.maxTime ?? (Math.max(...sectionTimes) || minTime + 1)
  const errorValues = [
    ...rows.map(row => Math.abs(row.ra_arcsec || 0)),
    ...rows.map(row => Math.abs(row.dec_arcsec || 0))
  ]
  const pulseValues = [
    ...rows.map(row => Math.abs(row.ra_pulse_ms || 0)),
    ...rows.map(row => Math.abs(row.dec_pulse_ms || 0))
  ]

  return {
    minTime,
    maxTime,
    maxError: Math.max(0.5, Math.max(...errorValues, 0)),
    normalError: Math.max(0.5, percentile(errorValues, 0.9)),
    maxPulse: Math.max(100, Math.max(...pulseValues, 0)),
    normalPulse: Math.max(25, percentile(pulseValues, 0.9))
  }
}

function guidingSectionLayout(domain, pointCount, zoomed = false) {
  const durationSeconds = Math.max(1, domain.maxTime - domain.minTime)
  const minWidth = zoomed
    ? Math.max(360, guidingChartViewportWidth.value || 1000)
    : 1000
  const naturalWidth = zoomed
    ? minWidth
    : Math.max(durationSeconds * 2.2, pointCount * 5, guidingChartViewportWidth.value)
  const svgWidth = Math.round(clamp(naturalWidth, minWidth, 9000))
  const leftX = GUIDING_SECTION_CHART_LEFT_X
  const plotWidth = Math.max(1, svgWidth - leftX - GUIDING_SECTION_CHART_RIGHT_PADDING)

  return {
    svgWidth,
    leftX,
    plotWidth,
    scrollWidth: plotWidth + GUIDING_SECTION_CHART_RIGHT_PADDING,
    rightX: leftX + plotWidth,
    centerX: leftX + plotWidth / 2
  }
}

function guidingSectionZoomDomain(sectionId, fullDomain) {
  const domain = guidingZoomDomains.value[sectionId]
  if (!domain) return null
  const minTime = clamp(domain.minTime, fullDomain.minTime, fullDomain.maxTime)
  const maxTime = clamp(domain.maxTime, fullDomain.minTime, fullDomain.maxTime)
  if (maxTime - minTime <= 0.5) return null
  return { minTime, maxTime }
}

function guidingRowsInDomain(rows, domain) {
  return rows.filter(row => {
    const time = guidingSectionTime(row)
    return time >= domain.minTime && time <= domain.maxTime
  })
}

function guidingRowsForLineDomain(rows, domain) {
  const result = []
  let previous = null
  let addedAfter = false

  rows.forEach(row => {
    const time = guidingSectionTime(row)
    if (time < domain.minTime) {
      previous = row
      return
    }
    if (time <= domain.maxTime) {
      if (previous && !result.length) {
        result.push(previous)
      }
      result.push(row)
      return
    }
    if (!addedAfter) {
      result.push(row)
      addedAfter = true
    }
  })

  return result
}

function guidingZoomSelection(sectionId, domain, layout) {
  const drag = guidingZoomDrag.value
  if (!drag || drag.sectionId !== sectionId) return null
  const startX = guidingSectionX(drag.startTime, domain, layout)
  const currentX = guidingSectionX(drag.currentTime, domain, layout)
  const x = clamp(Math.min(startX, currentX), layout.leftX, layout.rightX)
  const rightX = clamp(Math.max(startX, currentX), layout.leftX, layout.rightX)
  return {
    x,
    width: Math.max(0, rightX - x)
  }
}

function guidingSectionLinePath(rows, domain, layout, field) {
  if (!rows.length) return ''
  return rows.map((row, index) => {
    const x = guidingSectionX(guidingSectionTime(row), domain, layout)
    const y = guidingSectionErrorY(row[field] || 0, domain)
    return `${index === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`
  }).join(' ')
}

function guidingSectionPulseBars(rows, domain, layout) {
  const pulseRows = rows.filter(row => row.ra_pulse_ms || row.dec_pulse_ms)
  const step = Math.max(1, Math.ceil(pulseRows.length / 420))
  return pulseRows.filter((_, index) => index % step === 0).flatMap(row => {
    const bars = []
    const x = guidingSectionX(guidingSectionTime(row), domain, layout)
    if (row.ra_pulse_ms) {
      bars.push({
        x: x - 2,
        y1: 320,
        y2: guidingSectionPulseY(row.ra_pulse_ms, domain),
        className: 'guiding-ra-pulse'
      })
    }
    if (row.dec_pulse_ms) {
      bars.push({
        x: x + 2,
        y1: 320,
        y2: guidingSectionPulseY(row.dec_pulse_ms, domain),
        className: 'guiding-dec-pulse'
      })
    }
    return bars
  })
}

function guidingSectionDropPoints(drops, domain, layout) {
  return drops.map(drop => ({
    x: guidingSectionX(guidingSectionTime(drop), domain, layout),
    y: 212,
    reason: drop.reason
  }))
}

function guidingSectionDitherMarkers(events, domain, layout) {
  return events
    .filter(event => event.time !== null && event.time !== undefined)
    .map(event => ({
      x: guidingSectionX(guidingSectionTime(event), domain, layout),
      settle_sec: event.settle_sec,
      time: guidingSectionTime(event)
    }))
}

function guidingSectionTicks(domain, layout) {
  const { minTime, maxTime } = domain
  return [0, 0.25, 0.5, 0.75, 1].map((position, index) => {
    const seconds = minTime + (maxTime - minTime) * position
    return {
      x: layout.leftX + layout.plotWidth * position,
      anchor: index === 0 ? 'start' : index === 4 ? 'end' : 'middle',
      label: formatElapsedTime(seconds)
    }
  })
}

function guidingSectionErrorYAxisLabels(domain) {
  return [
    { y: 24, text: `+${formatMetric(domain.maxError, 1)}"` },
    { y: 99, text: '0"' },
    { y: 168, text: `-${formatMetric(domain.maxError, 1)}"` }
  ]
}

function guidingSectionPulseYAxisLabels(domain) {
  return [
    { y: 276, text: `+${formatMetric(domain.maxPulse, 0)}` },
    { y: 325, text: '0' },
    { y: 368, text: `-${formatMetric(domain.maxPulse, 0)}` }
  ]
}

function guidingSectionHover(section, domain, layout) {
  if (!guidingHover.value || guidingHover.value.sectionId !== section.id || !guidingHover.value.row) {
    return null
  }
  const row = guidingHover.value.row
  const x = guidingSectionX(guidingSectionTime(row), domain, layout)
  const tooltipWidth = 240
  const tooltipGap = 14
  const visibleLeft = guidingHover.value.visibleLeft ?? layout.leftX
  const visibleRight = guidingHover.value.visibleRight ?? layout.rightX
  const tooltipFitsRight = x + tooltipGap + tooltipWidth <= visibleRight
  const preferredTooltipX = tooltipFitsRight ? x + tooltipGap : x - tooltipWidth - tooltipGap
  const minTooltipX = visibleLeft + 8
  const maxTooltipX = Math.max(minTooltipX, visibleRight - tooltipWidth - 8)
  const lines = guidingSectionHoverLines(row)
  const ditherLine = guidingSectionHoverDitherLine(row, section.ditherEvents || [], domain, layout)
  const tooltipHeight = 164 + (ditherLine ? 24 : 0) + (section.zoomed ? 26 : 0)
  return {
    x,
    tooltipX: clamp(preferredTooltipX, minTooltipX, maxTooltipX),
    time: guidingTickLabel(row),
    physicalTime: row.physical_time_label || formatElapsedTime(guidingSectionTime(row)),
    line1: lines[0] || '',
    line2: lines[1] || '',
    line3: lines[2] || '',
    line4: lines[3] || '',
    line5: ditherLine,
    notice: section.zoomed ? t('guiding.zoomNotice') : '',
    noticeY: ditherLine ? 224 : 202,
    tooltipHeight
  }
}

function guidingSectionHoverDitherLine(row, events, domain, layout) {
  if (!events.length) return ''
  const rowTime = guidingSectionTime(row)
  const thresholdSeconds = ((domain.maxTime - domain.minTime || 1) / layout.plotWidth) * 12
  let nearest = null
  let nearestDistance = Infinity

  events.forEach(event => {
    const eventTime = guidingSectionTime(event)
    const distance = Math.abs(eventTime - rowTime)
    if (distance < nearestDistance) {
      nearest = event
      nearestDistance = distance
    }
  })

  if (!nearest || nearestDistance > thresholdSeconds) return ''
  const settle = nearest.settle_sec === null || nearest.settle_sec === undefined
    ? '—'
    : `${formatMetric(nearest.settle_sec, 1)}${t('session.secondsShort')}`
  return `Dither settle ${settle}`
}

function guidingSectionHoverLines(row) {
  if (row.kind === 'drop') {
    return [
      t('guiding.dropAxis'),
      row.reason,
      `SNR ${formatMetric(row.snr, 2)}`,
      `${t('guiding.massAxis')} ${formatMetric(row.star_mass, 0)}`
    ]
  }

  const lines = []
  if (showGuidingRa.value) {
    lines.push(`RA ${formatMetric(row.ra_arcsec, 2)}"`)
  }
  if (showGuidingDec.value) {
    lines.push(`DEC ${formatMetric(row.dec_arcsec, 2)}"`)
  }
  if (showGuidingRa.value) {
    lines.push(`RA ms ${formatMetric(row.ra_pulse_ms, 0)}`)
  }
  if (showGuidingDec.value) {
    lines.push(`DEC ms ${formatMetric(row.dec_pulse_ms, 0)}`)
  }
  return lines
}

function toggleGuidingSeries(series) {
  if (series === 'ra') {
    if (showGuidingRa.value && !showGuidingDec.value) return
    showGuidingRa.value = !showGuidingRa.value
  } else if (series === 'dec') {
    if (showGuidingDec.value && !showGuidingRa.value) return
    showGuidingDec.value = !showGuidingDec.value
  }
}

function guidingTickLabel(row) {
  return row.frame ? `${t('guiding.tick')} ${row.frame}` : formatElapsedTime(guidingSectionTime(row))
}

function guidingSectionTime(row) {
  return row.local_time ?? row.time ?? 0
}

function guidingSectionX(timeValue, domain, layout) {
  const range = domain.maxTime - domain.minTime || 1
  return layout.leftX + ((timeValue - domain.minTime) / range) * layout.plotWidth
}

function guidingSectionErrorY(value, domain) {
  const clampedValue = clamp(value, -domain.maxError, domain.maxError)
  const compressed = Math.asinh(clampedValue / domain.normalError)
  const maxCompressed = Math.asinh(domain.maxError / domain.normalError) || 1
  return 94 - (compressed / maxCompressed) * 70
}

function guidingSectionPulseY(value, domain) {
  const clampedValue = clamp(value, -domain.maxPulse, domain.maxPulse)
  const compressed = Math.asinh(clampedValue / domain.normalPulse)
  const maxCompressed = Math.asinh(domain.maxPulse / domain.normalPulse) || 1
  return 320 - (compressed / maxCompressed) * 46
}

function updateGuidingHover(event, chart) {
  const svg = event.currentTarget.ownerSVGElement
  if (!svg || !chart.allTicks.length) return

  const time = guidingPointerTime(event, chart)
  const row = nearestGuidingRow(chart.allTicks, time)
  const scrollContainer = svg.parentElement
  const visibleLeft = chart.layout.leftX + (scrollContainer?.scrollLeft || 0)
  const visibleRight = visibleLeft + (scrollContainer?.clientWidth || chart.layout.scrollWidth)
  guidingHover.value = {
    sectionId: chart.id,
    row,
    visibleLeft,
    visibleRight
  }
}

function guidingPointerTime(event, chart) {
  const svg = event.currentTarget.ownerSVGElement
  if (!svg) return chart.domain.minTime
  const rect = svg.getBoundingClientRect()
  const pointerX = chart.layout.leftX + ((event.clientX - rect.left) / rect.width) * chart.layout.scrollWidth
  const clampedX = clamp(pointerX, chart.layout.leftX, chart.layout.rightX)
  const range = chart.domain.maxTime - chart.domain.minTime || 1
  return chart.domain.minTime + ((clampedX - chart.layout.leftX) / chart.layout.plotWidth) * range
}

function startGuidingZoom(event, chart) {
  if (event.button !== 0) return
  const time = guidingPointerTime(event, chart)
  guidingHover.value = null
  guidingZoomDrag.value = {
    sectionId: chart.id,
    startTime: time,
    currentTime: time,
    startClientX: event.clientX,
    pointerId: event.pointerId
  }
  event.currentTarget.setPointerCapture?.(event.pointerId)
  event.preventDefault()
}

function handleGuidingPointerMove(event, chart) {
  const drag = guidingZoomDrag.value
  if (drag && drag.sectionId === chart.id) {
    guidingZoomDrag.value = {
      ...drag,
      currentTime: guidingPointerTime(event, chart)
    }
    guidingHover.value = null
    return
  }

  updateGuidingHover(event, chart)
}

function finishGuidingZoom(event, chart) {
  const drag = guidingZoomDrag.value
  if (!drag || drag.sectionId !== chart.id) {
    updateGuidingHover(event, chart)
    return
  }

  event.currentTarget.releasePointerCapture?.(drag.pointerId)
  const endTime = guidingPointerTime(event, chart)
  const minTime = Math.min(drag.startTime, endTime)
  const maxTime = Math.max(drag.startTime, endTime)
  const selectedPixels = Math.abs(event.clientX - drag.startClientX)
  const selectedSeconds = maxTime - minTime
  const minSelectedSeconds = Math.max(0.5, (chart.domain.maxTime - chart.domain.minTime) * 0.002)

  guidingZoomDrag.value = null

  if (selectedPixels < 8 || selectedSeconds < minSelectedSeconds) {
    updateGuidingHover(event, chart)
    return
  }

  guidingZoomDomains.value = {
    ...guidingZoomDomains.value,
    [chart.id]: { minTime, maxTime }
  }
  const scrollContainer = event.currentTarget.ownerSVGElement?.parentElement
  if (scrollContainer) {
    scrollContainer.scrollLeft = 0
  }
  guidingHover.value = null
}

function cancelGuidingZoom(event) {
  const drag = guidingZoomDrag.value
  if (drag) {
    event.currentTarget.releasePointerCapture?.(drag.pointerId)
  }
  guidingZoomDrag.value = null
}

function handleGuidingPointerLeave() {
  if (!guidingZoomDrag.value) {
    clearGuidingHover()
  }
}

function resetGuidingZoom(sectionId) {
  const nextDomains = { ...guidingZoomDomains.value }
  delete nextDomains[sectionId]
  guidingZoomDomains.value = nextDomains
  guidingZoomDrag.value = null
  guidingHover.value = null
}

function clearGuidingHover() {
  guidingHover.value = null
}

function updateGuidingMiniHover(event) {
  const svg = event.currentTarget.ownerSVGElement
  const rows = guidingMiniRows.value
  if (!svg || !rows.length) return

  const time = guidingMiniPointerTime(event)
  guidingMiniHoverRow.value = nearestGuidingMiniRow(rows, time)
}

function guidingMiniPointerTime(event) {
  const svg = event.currentTarget.ownerSVGElement
  if (!svg) return guidingMiniDomain.value.minTime
  const rect = svg.getBoundingClientRect()
  const pointerX = ((event.clientX - rect.left) / rect.width) * guidingMiniChartWidth.value
  const clampedX = clamp(pointerX, 54, guidingMiniChartWidth.value - 20)
  const { minTime, maxTime } = guidingMiniDomain.value
  const range = maxTime - minTime || 1
  return minTime + ((clampedX - 54) / (guidingMiniChartWidth.value - 74)) * range
}

function startGuidingMiniZoom(event) {
  if (event.button !== 0) return
  const time = guidingMiniPointerTime(event)
  guidingMiniHoverRow.value = null
  guidingMiniZoomDrag.value = {
    startTime: time,
    currentTime: time,
    startClientX: event.clientX,
    pointerId: event.pointerId
  }
  event.currentTarget.setPointerCapture?.(event.pointerId)
  event.preventDefault()
}

function handleGuidingMiniPointerMove(event) {
  const drag = guidingMiniZoomDrag.value
  if (drag) {
    guidingMiniZoomDrag.value = {
      ...drag,
      currentTime: guidingMiniPointerTime(event)
    }
    guidingMiniHoverRow.value = null
    return
  }

  updateGuidingMiniHover(event)
}

function finishGuidingMiniZoom(event) {
  const drag = guidingMiniZoomDrag.value
  if (!drag) {
    updateGuidingMiniHover(event)
    return
  }

  event.currentTarget.releasePointerCapture?.(drag.pointerId)
  const endTime = guidingMiniPointerTime(event)
  const minTime = Math.min(drag.startTime, endTime)
  const maxTime = Math.max(drag.startTime, endTime)
  const selectedPixels = Math.abs(event.clientX - drag.startClientX)
  const selectedSeconds = maxTime - minTime
  const minSelectedSeconds = Math.max(0.5, (guidingMiniDomain.value.maxTime - guidingMiniDomain.value.minTime) * 0.002)

  guidingMiniZoomDrag.value = null

  if (selectedPixels < 8 || selectedSeconds < minSelectedSeconds) {
    updateGuidingMiniHover(event)
    return
  }

  guidingMiniZoomDomain.value = { minTime, maxTime }
  guidingMiniHoverRow.value = null
}

function cancelGuidingMiniZoom(event) {
  const drag = guidingMiniZoomDrag.value
  if (drag) {
    event.currentTarget.releasePointerCapture?.(drag.pointerId)
  }
  guidingMiniZoomDrag.value = null
}

function handleGuidingMiniPointerLeave() {
  if (!guidingMiniZoomDrag.value) {
    clearGuidingMiniHover()
  }
}

function resetGuidingMiniZoom() {
  guidingMiniZoomDomain.value = null
  guidingMiniZoomDrag.value = null
  guidingMiniHoverRow.value = null
}

function clearGuidingMiniHover() {
  guidingMiniHoverRow.value = null
}

function nearestGuidingRow(rows, time) {
  if (rows.length === 1) return rows[0]
  let left = 0
  let right = rows.length - 1

  while (left < right) {
    const middle = Math.floor((left + right) / 2)
    if (guidingSectionTime(rows[middle]) < time) {
      left = middle + 1
    } else {
      right = middle
    }
  }

  const current = rows[left]
  const previous = rows[left - 1]
  if (!previous) return current

  return Math.abs(guidingSectionTime(previous) - time) <= Math.abs(guidingSectionTime(current) - time)
    ? previous
    : current
}

function nearestGuidingMiniRow(rows, time) {
  if (rows.length === 1) return rows[0]
  let left = 0
  let right = rows.length - 1

  while (left < right) {
    const middle = Math.floor((left + right) / 2)
    if ((rows[middle].time ?? 0) < time) {
      left = middle + 1
    } else {
      right = middle
    }
  }

  const current = rows[left]
  const previous = rows[left - 1]
  if (!previous) return current

  return Math.abs((previous.time ?? 0) - time) <= Math.abs((current.time ?? 0) - time)
    ? previous
    : current
}

function guidingLinePath(field) {
  const rows = guidingChartRows.value
  if (!rows.length) return ''
  const { minTime, maxTime } = guidingChartDomain.value
  const gapLimit = Math.max(8, (maxTime - minTime) / 180)
  return rows.map((row, index) => {
    const x = guidingChartX(row.time)
    const y = guidingErrorY(row[field] || 0)
    const isNewSection = index > 0 && row.section_index !== rows[index - 1].section_index
    const command = index === 0 || isNewSection || row.time - rows[index - 1].time > gapLimit ? 'M' : 'L'
    return `${command}${x.toFixed(1)} ${y.toFixed(1)}`
  }).join(' ')
}

function guidingChartX(timeValue) {
  const { minTime, maxTime } = guidingChartDomain.value
  const range = maxTime - minTime || 1
  return 92 + ((timeValue - minTime) / range) * 4068
}

function guidingErrorY(value) {
  const { maxError } = guidingChartDomain.value
  const scale = 70 / maxError
  const clampedValue = clamp(value, -maxError, maxError)
  return 94 - clampedValue * scale
}

function guidingPulseY(value) {
  const { maxPulse } = guidingChartDomain.value
  const scale = 46 / maxPulse
  const clampedValue = clamp(value, -maxPulse, maxPulse)
  return 250 - clampedValue * scale
}

function guidingMiniLinePath(field, domain, top, bottom) {
  const rows = guidingMiniLineRows.value.filter(row => row[field] !== null && row[field] !== undefined)
  if (!rows.length) return ''
  return rows.map((row, index) => {
    const x = guidingMiniX(row.time)
    const y = guidingMiniY(row[field], domain, top, bottom)
    return `${index === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`
  }).join(' ')
}

function guidingMiniX(timeValue) {
  const { minTime, maxTime } = guidingMiniDomain.value
  const range = maxTime - minTime || 1
  return 54 + ((timeValue - minTime) / range) * (guidingMiniChartWidth.value - 74)
}

function guidingMiniY(value, domain, top = 32, bottom = 96) {
  const range = domain.max - domain.min || 1
  return bottom - ((value - domain.min) / range) * (bottom - top)
}

function valueDomain(values) {
  const numericValues = values
    .filter(value => value !== null && value !== undefined && !Number.isNaN(Number(value)))
    .map(Number)
  if (!numericValues.length) return { min: 0, max: 1 }
  const min = Math.min(...numericValues)
  const max = Math.max(...numericValues)
  if (min === max) return { min: min - 1, max: max + 1 }
  const padding = (max - min) * 0.08
  return { min: min - padding, max: max + padding }
}

function percentile(values, ratio) {
  const numericValues = values
    .filter(value => value !== null && value !== undefined && !Number.isNaN(Number(value)))
    .map(Number)
    .sort((a, b) => a - b)
  if (!numericValues.length) return 0
  const index = Math.min(numericValues.length - 1, Math.floor((numericValues.length - 1) * ratio))
  return numericValues[index]
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value))
}

function formatElapsedTime(seconds) {
  const total = Math.max(0, Math.round(seconds || 0))
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`
}

async function loadSession() {
  loading.value = true
  guideLogs.value = []
  guidingAnalysis.value = null
  selectedGuideLogFilename.value = ''
  guidingError.value = ''
  const id = parseInt(route.params.id)
  if (isNaN(id)) {
    router.push('/sessions')
    return
  }
  try {
    session.value = await sessionStore.fetchSessionById(id)
    const idx = sessionStore.items.findIndex(s => s.id === id)
    if (idx !== -1) {
      sessionStore.items[idx] = session.value
    } else {
      sessionStore.items.push(session.value)
    }
  } catch (e) {
    session.value = null
  }
  loading.value = false
}

function editSession() {
  router.push(`/sessions/${session.value.id}/edit`)
}

function deleteSession() {
  confirmDelete.value = true
}

async function confirmDeleteSession() {
  try {
    await sessionStore.deleteSession(session.value.id)
    showToast?.(t('session.deleted'), 'success')
    router.push('/sessions')
  } catch (error) {
    console.error(error)
    showToast?.(t('session.deleteError'), 'error')
  }
}

const moonPhaseIcon = computed(() => {
  if (!session.value?.moon_phase?.phase_key) return 'mdi-weather-night'
  const icons = {
    'new_moon': 'mdi-moon-new',
    'waxing_crescent': 'mdi-moon-waxing-crescent',
    'first_quarter': 'mdi-moon-first-quarter',
    'waxing_gibbous': 'mdi-moon-waxing-gibbous',
    'full_moon': 'mdi-moon-full',
    'waning_gibbous': 'mdi-moon-waning-gibbous',
    'last_quarter': 'mdi-moon-last-quarter',
    'waning_crescent': 'mdi-moon-waning-crescent'
  }
  return icons[session.value.moon_phase.phase_key] || 'mdi-weather-night'
})


watch(() => route.params.id, () => {
  loadSession()
})

onMounted(() => {
  loadSession()
})

watch(guidingChartsElement, (element, _previousElement, onCleanup) => {
  if (!element) {
    guidingChartViewportWidth.value = 0
    return
  }

  const updateGuidingChartViewportWidth = () => {
    guidingChartViewportWidth.value = Math.ceil(element.clientWidth || 0)
  }

  updateGuidingChartViewportWidth()

  if (typeof ResizeObserver === 'undefined') return

  const observer = new ResizeObserver(updateGuidingChartViewportWidth)
  observer.observe(element)
  onCleanup(() => observer.disconnect())
}, { flush: 'post' })

watch(guidingMiniChartElement, (element, _previousElement, onCleanup) => {
  if (!element) {
    guidingMiniChartViewportWidth.value = 420
    return
  }

  const updateGuidingMiniChartViewportWidth = () => {
    guidingMiniChartViewportWidth.value = Math.ceil(element.clientWidth || 420)
  }

  updateGuidingMiniChartViewportWidth()

  if (typeof ResizeObserver === 'undefined') return

  const observer = new ResizeObserver(updateGuidingMiniChartViewportWidth)
  observer.observe(element)
  onCleanup(() => observer.disconnect())
}, { flush: 'post' })
</script>

<style scoped>

.v-card-title span {
  word-break: break-word;
  white-space: normal;
  overflow-wrap: break-word;
  max-width: calc(100% - 48px); /* оставляет место для кнопки избранного */
}

.photo-gallery {
  max-width: 100%;
}
.session-column {
  display: flex;
  flex-direction: column;
}
.session-section {
  padding: 12px 0;
}
.source-folder-section {
  margin-top: auto;
}
.source-folder-display {
  display: flex;
  align-items: stretch;
  gap: 8px;
  min-width: 0;
}
.source-folder-path {
  display: flex;
  align-items: center;
  flex: 1 1 auto;
  gap: 8px;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid rgba(var(--v-theme-primary), 0.22);
  border-radius: 9px;
  color: rgba(var(--v-theme-on-surface), 0.72);
  background: rgba(var(--v-theme-primary), 0.055);
}
.source-folder-path span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.source-folder-open-btn {
  flex: 0 0 48px;
  width: 48px;
  height: 48px;
  border-radius: 9px;
}
.main-photo-frame {
  position: relative;
}

.main-photo {
  border-radius: 8px;
  background: #eee;
  cursor: pointer;
}

.main-photo-map-preview-btn {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 2;
  color: #fff;
  background: rgba(10, 14, 24, 0.62);
  border: 1px solid rgba(255, 255, 255, 0.24);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.34);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
}
.notes-content {
  width: 100%;
  padding: 8px;
  background: rgba(0,0,0,0.02);
  border-radius: 8px;
  box-sizing: border-box;
}

.notes-content :deep(p),
.notes-content :deep(div) {
  margin-left: 0 !important;
  padding-left: 0 !important;
  max-width: none !important;
  width: 100% !important;
}

.notes-content :deep(*) {
  max-width: none !important;
}

.notes-content :deep(blockquote) {
  border-left: 4px solid currentColor;
  margin: 0.5rem 0;
  padding-left: 1rem;
  opacity: 0.86;
}

.notes-content :deep(ol),
.notes-content :deep(ul) {
  box-sizing: border-box;
  margin: 0.5rem 0;
  padding-inline-start: 2rem !important;
  list-style-position: outside;
}

.notes-content :deep(li) {
  padding-inline-start: 0.25rem;
  overflow-wrap: anywhere;
}

.notes-content :deep(li > ol),
.notes-content :deep(li > ul) {
  margin: 0.25rem 0;
}
.session-footer-actions {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
  align-items: center;
  gap: 16px;
  width: 100%;
}
.session-footer-actions-left,
.session-footer-actions-center,
.session-footer-actions-right {
  display: flex;
  align-items: center;
  min-width: 0;
}
.session-footer-actions-center {
  justify-content: center;
}
.session-footer-actions-right {
  justify-content: flex-end;
}
.session-logs-menu-btn {
  min-width: 196px;
}
.session-logs-menu {
  min-width: 236px;
  padding: 6px;
  border-radius: 10px;
}
.session-logs-menu--dark {
  color: var(--astro-text) !important;
  background:
    radial-gradient(circle at 10% 0%, rgba(93, 125, 240, 0.12), transparent 42%),
    linear-gradient(135deg, rgba(39, 48, 68, 0.99), rgba(25, 32, 47, 0.99)) !important;
  border: 1px solid var(--astro-card-border) !important;
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.34) !important;
}
.session-logs-menu--light {
  color: var(--astro-text) !important;
  background:
    radial-gradient(circle at 10% 0%, rgba(202, 226, 255, 0.42), transparent 44%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.99), rgba(244, 247, 252, 0.99)) !important;
  border: 1px solid rgba(132, 143, 160, 0.22) !important;
  box-shadow: 0 18px 42px rgba(35, 42, 58, 0.18) !important;
}
.session-logs-menu__item {
  width: 100%;
  justify-content: flex-start;
  color: var(--astro-text) !important;
  border-radius: 8px;
}
.session-logs-menu--dark .session-logs-menu__item:hover {
  background: rgba(212, 220, 241, 0.09) !important;
}
.session-logs-menu--light .session-logs-menu__item:hover {
  background: rgba(65, 83, 123, 0.07) !important;
}
.session-logs-menu__item :deep(.v-btn__content) {
  width: 100%;
  justify-content: flex-start;
}
.session-logs-menu__item :deep(.v-btn__overlay) {
  opacity: 0 !important;
}
.session-guiding-view-btn__beta {
  display: inline-flex;
  align-items: center;
  height: 15px;
  margin-left: 8px;
  padding: 0 5px;
  border-radius: 999px;
  background: rgb(var(--v-theme-error));
  color: rgb(var(--v-theme-on-error));
  font-size: 0.58rem;
  font-weight: 700;
  line-height: 1;
  letter-spacing: 0;
  text-transform: lowercase;
}
.session-detail-surface-card {
  max-height: calc(100dvh - 48px);
  display: flex;
  flex-direction: column;
}
.session-detail-surface-card :deep(.v-card-text) {
  overflow: hidden;
  flex: 1 1 auto;
}
.session-detail-surface-card :deep(.guiding-dialog-content) {
  overflow-y: auto;
}
.guiding-dialog-content {
  min-height: 340px;
}
.guiding-log-toolbar {
  display: flex;
  align-items: stretch;
  gap: 12px;
  max-width: 760px;
  margin-bottom: 16px;
}
.guiding-log-toolbar :deep(.v-input) {
  flex: 1 1 auto;
  min-width: 0;
}
.guiding-open-log-btn {
  flex: 0 0 auto;
  height: 56px !important;
  min-height: 56px;
}
.guiding-stats-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
}
.guiding-stats-grid :deep(.card-type-1) {
  --card-type-1-content-width: 112px;
  align-items: start;
  min-height: 136px;
}
.guiding-stats-grid :deep(.card-type-1__title) {
  font-size: 0.95rem;
}
.guiding-stats-grid :deep(.card-type-1__description) {
  font-size: 0.82rem;
}
.guiding-detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(320px, 0.85fr);
  gap: 14px;
  margin-top: 14px;
}
.guiding-detail-grid > :first-child {
  grid-column: 1 / -1;
}
.guiding-error-panel {
  margin-top: 14px;
}
.guiding-loss-panel--wide {
  margin-top: 14px;
}
.guiding-panel {
  min-width: 0;
  padding: 18px 20px;
  border: 1px solid rgba(var(--v-theme-primary), 0.22);
  border-radius: 12px;
  background: rgba(var(--v-theme-primary), 0.055);
  box-shadow: 0 10px 24px rgba(38, 54, 92, 0.08);
}
.guiding-panel h3 {
  margin: 0 0 14px;
  color: rgba(var(--v-theme-on-surface), 0.82);
  font-size: 1rem;
  font-weight: 700;
  line-height: 1.25;
}
.guiding-panel-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}
.guiding-panel-heading h3 {
  margin: 0;
}
.guiding-diagnostic-panel {
  height: 300px;
  overflow: hidden;
}
.guiding-diagnostic-table {
  display: grid;
  gap: 8px;
  max-height: 230px;
  overflow-x: hidden;
  overflow-y: auto;
  padding-right: 6px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
  font-size: 0.82rem;
}
.guiding-diagnostic-row {
  display: grid;
  grid-template-columns: 60px 92px minmax(150px, 1fr) 76px;
  gap: 12px;
  align-items: baseline;
  color: rgba(var(--v-theme-on-surface), 0.72);
}
.guiding-diagnostic-row--head {
  color: rgba(var(--v-theme-on-surface), 0.62);
  font-weight: 700;
}
.guiding-diagnostic-row span {
  min-width: 0;
  overflow-wrap: anywhere;
}
.guiding-diagnostic-impact--warning {
  color: rgb(var(--v-theme-warning));
}
.guiding-diagnostic-impact--critical {
  color: rgb(var(--v-theme-error));
}
.guiding-diagnostic-empty {
  color: rgba(var(--v-theme-on-surface), 0.58);
  font-size: 0.9rem;
  font-weight: 600;
}
.guiding-dither-panel {
  height: 300px;
  overflow: hidden;
}
.guiding-dither-chart-wrap {
  overflow-x: auto;
  overflow-y: hidden;
  padding-bottom: 8px;
}
.guiding-dither-chart {
  max-width: none;
}
.guiding-section-charts {
  display: grid;
  gap: 18px;
}
.guiding-section-chart {
  min-width: 0;
}
.guiding-section-chart__title {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 8px;
  color: rgba(var(--v-theme-on-surface), 0.82);
  font-size: 0.95rem;
  font-weight: 700;
  line-height: 1.25;
}
.guiding-section-chart__summary {
  color: rgba(var(--v-theme-on-surface), 0.58);
  font-size: 0.82rem;
  font-weight: 600;
}
.guiding-section-chart__reset {
  margin-left: auto;
}
.guiding-chart-frame {
  display: flex;
  min-height: 480px;
  min-width: 0;
}
.guiding-chart-fixed-axis {
  display: block;
  flex: 0 0 auto;
  height: 460px;
}
.guiding-series-toggle {
  cursor: pointer;
  outline: none;
}
.guiding-series-toggle--disabled {
  opacity: 0.48;
}
.guiding-series-checkbox {
  fill: rgba(var(--v-theme-surface), 0.24);
  stroke: rgba(var(--v-theme-on-surface), 0.48);
  stroke-width: 1.4;
}
.guiding-series-check {
  fill: none;
  stroke: rgb(var(--v-theme-primary));
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 2;
}
.guiding-chart-wrap {
  flex: 1 1 auto;
  min-width: 0;
  overflow-x: auto;
  overflow-y: hidden;
  padding-bottom: 8px;
}
.guiding-error-chart {
  display: block;
  max-width: none;
  height: 460px;
}
.guiding-chart-axis {
  stroke: rgba(var(--v-theme-on-surface), 0.16);
  stroke-width: 1;
}
.guiding-chart-zero {
  stroke: rgba(var(--v-theme-on-surface), 0.22);
  stroke-width: 1;
}
.guiding-chart-label,
.guiding-chart-time,
.guiding-chart-scale,
.guiding-chart-axis-title {
  fill: rgba(var(--v-theme-on-surface), 0.72);
  font-weight: 600;
}
.guiding-chart-label,
.guiding-chart-time {
  font-size: 18px;
}
.guiding-chart-label--compact {
  font-size: 14px;
}
.guiding-chart-label--middle {
  dominant-baseline: middle;
}
.guiding-chart-scale,
.guiding-chart-axis-title {
  font-size: 14px;
}
.guiding-series-legend-line {
  stroke-linecap: round;
  stroke-width: 3;
}
.guiding-series-legend-line--ra {
  stroke: rgb(var(--v-theme-primary));
}
.guiding-series-legend-line--dec {
  stroke: rgb(var(--v-theme-warning));
}
.guiding-dec-line,
.guiding-ra-line {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 4;
}
.guiding-dec-line {
  stroke: rgb(var(--v-theme-warning));
}
.guiding-ra-line {
  stroke: rgb(var(--v-theme-primary));
}
.guiding-dec-pulse,
.guiding-ra-pulse {
  stroke-linecap: round;
  stroke-width: 2;
  opacity: 0.58;
}
.guiding-dec-pulse {
  stroke: rgb(var(--v-theme-warning));
}
.guiding-ra-pulse {
  stroke: rgb(var(--v-theme-primary));
}
.guiding-dither-marker {
  stroke: rgba(var(--v-theme-warning), 0.72);
  stroke-dasharray: 5 7;
  stroke-linecap: round;
  stroke-width: 1.4;
  vector-effect: non-scaling-stroke;
}
.guiding-drop-point {
  fill: rgb(var(--v-theme-error));
  stroke: rgba(var(--v-theme-on-error), 0.82);
  stroke-width: 1;
}
.guiding-zoom-selection {
  fill: rgba(var(--v-theme-primary), 0.16);
  stroke: rgba(var(--v-theme-primary), 0.58);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}
.guiding-chart-hitarea {
  fill: transparent;
  cursor: crosshair;
  touch-action: none;
}
.guiding-hover-line {
  stroke: rgba(var(--v-theme-on-surface), 0.62);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}
.guiding-hover-line--mini {
  stroke: rgb(var(--v-theme-primary));
  stroke-width: 1.5;
}
.guiding-hover-tooltip {
  fill: rgba(var(--v-theme-primary), 0.055);
  stroke: rgba(var(--v-theme-primary), 0.42);
  stroke-width: 1;
  filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.18));
}
.guiding-hover-text {
  fill: rgba(var(--v-theme-on-surface), 0.78);
  font-size: 15px;
  font-weight: 600;
}
.guiding-hover-text--strong {
  fill: rgba(var(--v-theme-on-surface), 0.9);
  font-weight: 700;
}
.guiding-hover-text--dither {
  fill: rgba(var(--v-theme-warning), 0.92);
  font-weight: 700;
}
.guiding-hover-text--notice {
  fill: rgba(var(--v-theme-warning), 0.9);
  font-size: 12px;
  font-weight: 700;
}
.guiding-mini-chart {
  display: block;
  width: 100%;
  height: 180px;
}
.guiding-snr-mass-chart {
  height: 330px;
}
.guiding-mini-axis-label {
  fill: rgba(var(--v-theme-on-surface), 0.74);
  font-size: 13px;
  font-weight: 700;
}
.guiding-snr-line,
.guiding-mass-line {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 3;
}
.guiding-snr-line {
  stroke: rgb(var(--v-theme-primary));
}
.guiding-mass-line {
  stroke: rgb(var(--v-theme-warning));
}
.guiding-low-snr-point {
  fill: rgb(var(--v-theme-error));
  stroke: rgba(var(--v-theme-surface), 0.9);
  stroke-width: 1.5;
}
.guiding-settling-bar {
  fill: rgba(var(--v-theme-primary), 0.58);
}
.guiding-settling-bar--slow {
  fill: rgb(var(--v-theme-warning));
}
.guiding-legend {
  color: rgba(var(--v-theme-on-surface), 0.72);
  font-size: 0.86rem;
  font-weight: 600;
}
.guiding-loss-list {
  display: grid;
  column-gap: 24px;
  row-gap: 10px;
}
.guiding-loss-list--three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}
.guiding-loss-list--four {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}
.guiding-loss-event {
  display: grid;
  gap: 3px;
}
.guiding-loss-event div {
  display: flex;
  align-items: baseline;
  gap: 14px;
  min-width: 0;
  color: rgba(var(--v-theme-on-surface), 0.78);
}
.guiding-loss-event strong,
.guiding-loss-event span {
  font-size: 0.95rem;
  line-height: 1.18;
}
.guiding-loss-event small {
  color: rgba(var(--v-theme-on-surface), 0.62);
  font-size: 0.86rem;
  line-height: 1.18;
}
.w-100 {
  width: 100%;
}

@media (max-width: 1100px) {
  .guiding-stats-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .guiding-detail-grid {
    grid-template-columns: 1fr;
  }
  .guiding-loss-list--three,
  .guiding-loss-list--four {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .guiding-stats-grid {
    grid-template-columns: 1fr;
  }
  .guiding-loss-list--three,
  .guiding-loss-list--four {
    grid-template-columns: 1fr;
  }
}
</style>
