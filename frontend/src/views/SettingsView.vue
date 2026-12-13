<!--ASTROLoger/frontend/src/views/SettingsView.vue-->
<template>
  <v-container class="settings-view">
    <v-row>
      <v-col>
        <div class="text-h5 font-weight-medium mb-4 settings-title">{{ $t('settings.title') }}</div>
      </v-col>
    </v-row>
    <v-expansion-panels variant="accordion" class="settings-panels">
      <!-- Группа: Съёмочная сессия -->
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left  class="mr-2">mdi-camera</v-icon>
          {{ $t('settings.sessionGroup') }}
          <template v-slot:actions>
            <v-btn size="small" color="primary" class="settings-reset-btn" @click.stop="resetSessionSettings">
              {{ $t('settings.reset') }}
            </v-btn>
          </template>
        </v-expansion-panel-title>
        <v-expansion-panel-text>

          <v-row>
            <v-col cols="12" md="12">
              <Slider
                v-model="itemsPerPage"
                :label="$t('settings.itemsPerPage')"
                min="2"
                max="20"
                step="2"
                thumb-label="always"
                density="compact"
              />
            </v-col>
          </v-row>
        </v-expansion-panel-text>
      </v-expansion-panel>

      <!-- Группа: Календарь -->
      <!--v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left  class="mr-2">mdi-calendar</v-icon>
          {{ $t('settings.calendarGroup') }}
          <template v-slot:actions>
            <v-btn size="small" color="primary" class="settings-reset-btn" @click.stop="resetCalendarSettings">
              {{ $t('settings.reset') }}
            </v-btn>
          </template>
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <v-select
            v-model="firstDayOfWeek"
            :items="weekDays"
            item-title="title"
            item-value="value"
            :label="$t('settings.firstDayOfWeek')"
            density="compact"
          ></v-select>
        </v-expansion-panel-text>
      </v-expansion-panel-->
      <!--TODO: добавить реализацию-->

      <!-- Группа: Карта засветки -->
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-map</v-icon>
          {{ $t('settings.lightMapGroup') }}
          <template v-slot:actions>
            <v-btn size="small" color="primary" class="settings-reset-btn" @click.stop="resetLightMapSettings">
              {{ $t('settings.reset') }}
            </v-btn>
          </template>
        </v-expansion-panel-title>
        <v-expansion-panel-text>
            <v-row>
              <v-col cols="12" md="6">
                <Slider
                  v-model="lightMapOpacityLocal"
                  :label="$t('settings.lightMapOpacity')"
                  min="0"
                  max="1"
                  step="0.05"
                  thumb-label="always"
                  density="compact"
                />
              </v-col>
              <v-col cols="12" md="6">
                <Switch
                  v-model="showMarkersOnMapLocal"
                  :label="$t('settings.showMarkersOnMap')"                
                  color="primary"
                  hide-details
                />
              </v-col>
              <v-col cols="12">
                <div class="light-pollution-file-card">
                  <div class="light-pollution-file-copy">
                    <div class="light-pollution-file-title">
                      {{ $t('settings.lightPollutionMapFile') }}
                    </div>
                    <div class="light-pollution-file-status">
                      <v-icon
                        size="18"
                        :color="lightPollutionMapStatus.exists ? 'success' : 'warning'"
                      >
                        {{ lightPollutionMapStatus.exists ? 'mdi-check-circle-outline' : 'mdi-alert-circle-outline' }}
                      </v-icon>
                      <span>
                        {{ lightPollutionMapStatus.exists ? $t('settings.lightPollutionMapReady') : $t('settings.lightPollutionMapMissing') }}
                      </span>
                    </div>
                    <div class="light-pollution-file-hint">
                      {{ $t('settings.lightPollutionMapHint') }}
                    </div>
                    <div class="light-pollution-file-download">
                      {{ $t('settings.lightPollutionMapDownloadHint') }}
                      <a
                        :href="lightPollutionMapDownloadUrl"
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {{ $t('settings.downloadLightPollutionMap') }}
                      </a>
                    </div>
                  </div>
                  <div class="light-pollution-file-actions">
                    <input
                      ref="lightPollutionFileInput"
                      type="file"
                      accept=".tif,.tiff,image/tiff"
                      class="d-none"
                      @change="uploadLightPollutionMap"
                    />
                    <v-btn
                      color="primary"
                      variant="tonal"
                      prepend-icon="mdi-file-upload-outline"
                      :loading="lightPollutionMapUploading"
                      :disabled="lightPollutionMapUploading"
                      @click="triggerLightPollutionMapSelect"
                    >
                      {{ $t('settings.selectLightPollutionMap') }}
                    </v-btn>
                    <div
                      v-if="lightPollutionMapUploading"
                      class="light-pollution-upload-progress"
                    >
                      <v-progress-linear
                        :model-value="lightPollutionMapUploadProgress"
                        color="primary"
                        height="8"
                        rounded
                      />
                      <div class="light-pollution-upload-percent">
                        {{ lightPollutionMapUploadProgress }}%
                      </div>
                    </div>
                  </div>
                </div>
              </v-col>
            </v-row>            
        </v-expansion-panel-text>
      </v-expansion-panel>
      <!-- Группа: Карта неба -->
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-weather-night</v-icon>
          {{ $t('settings.skyMapGroup') }}
          <template v-slot:actions>
            <v-btn size="small" color="primary" class="settings-reset-btn" @click.stop="resetSkyMapSettings">
              {{ $t('settings.reset') }}
            </v-btn>
          </template>
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="skyMapDateTimeLocal"
                :label="$t('settings.skyMapDateTime')"
                type="datetime-local"
                density="compact"
              />
            </v-col>
            <v-col cols="12" md="6">
              <Select
                v-model="skyMapStarLimitLocal"
                :items="skyMapStarLimits"
                item-title="title"
                item-value="value"
                :label="$t('settings.skyMapStarLimit')"
                density="compact"
              />
            </v-col>
            <v-col cols="12" md="6">
              <Select
                v-model="skyMapImageSurveyLocal"
                :items="skyMapImageSurveys"
                item-title="title"
                item-value="value"
                :label="$t('settings.skyMapImageSurvey')"
                density="compact"
              />
            </v-col>
            <v-col cols="12" md="6">
              <Slider
                v-model="skyMapPhotoLongPressMsLocal"
                :label="$t('settings.skyMapPhotoLongPressMs')"
                min="200"
                max="450"
                step="25"
                thumb-label="always"
                density="compact"
              />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch
                v-model="skyMapAutoShowImageOnSearchLocal"
                :label="$t('settings.skyMapAutoShowImageOnSearch')"
                color="primary"
                hide-details
              />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowPlanetsLocal" :label="$t('settings.skyMapShowPlanets')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapAnimatePlanetsLocal" :label="$t('settings.skyMapAnimatePlanets')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowCapturedTargetsLocal" :label="$t('settings.skyMapShowCapturedTargets')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowDSOLocal" :label="$t('settings.skyMapShowDSO')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowStarLabelsLocal" :label="$t('settings.skyMapShowStarLabels')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowDSOLabelsLocal" :label="$t('settings.skyMapShowDSOLabels')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowConstellationsLocal" :label="$t('settings.skyMapShowConstellations')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowConstellationBoundsLocal" :label="$t('settings.skyMapShowConstellationBounds')" color="primary" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="4">
              <v-switch v-model="skyMapShowGridLocal" :label="$t('settings.skyMapShowGrid')" color="primary" hide-details />
            </v-col>
            <v-col v-if="catalogSources.length" cols="12">
              <div class="text-body-2 mb-2">{{ $t('settings.skyMapVisibleCatalogs') }}</div>
              <v-row dense>
                <v-col
                  v-for="source in catalogSources"
                  :key="source.id"
                  cols="12"
                  sm="6"
                  md="4"
                >
                  <v-switch
                    :model-value="skyMapCatalogVisible(source.code)"
                    :label="`${source.display_name} (${source.object_count})`"
                    color="primary"
                    hide-details
                    @update:model-value="setSkyMapCatalogVisible(source.code, $event)"
                  />
                </v-col>
              </v-row>
            </v-col>
          </v-row>
        </v-expansion-panel-text>
      </v-expansion-panel>
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-palette</v-icon>
          {{ $t('settings.uiGroup') }}
          <template v-slot:actions>
            <v-btn size="small" color="primary" class="settings-reset-btn" @click.stop="resetInterfaceSettings">
              {{ $t('settings.reset') }}
            </v-btn>
          </template>
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <div class="settings-section">
            <div class="settings-section-title">{{ $t('settings.lightThemeBackground') }}</div>
            <div class="settings-section-body">
              <v-radio-group v-model="lightBackgroundTypeLocal" hide-details class="wallpaper-choice-group">
                <div class="wallpaper-choice">
                  <div
                    class="wallpaper-preview wallpaper-preview--light"
                    role="img"
                    :aria-label="$t('settings.wallpaperPreviewLight')"
                  />
                  <v-radio :label="$t('settings.defaultBackground')" value="default" />
                </div>
                <div class="wallpaper-choice">
                  <div
                    class="wallpaper-preview wallpaper-preview--light-custom"
                    :style="customWallpaperPreviewStyle('light')"
                    role="img"
                    :aria-label="$t('settings.wallpaperPreviewCustomLight')"
                  />
                  <v-radio :label="$t('settings.customWallpaper')" value="custom" />
                </div>
              </v-radio-group>
              <div v-if="lightBackgroundTypeLocal === 'custom'" class="mt-3">
                <input
                  ref="lightWallpaperInput"
                  type="file"
                  accept=".jpg,.jpeg,image/jpeg"
                  style="display: none"
                  @change="uploadWallpaper($event, 'light')"
                />
                <v-btn
                  color="primary"
                  prepend-icon="mdi-image-plus"
                  :loading="lightWallpaperUploading"
                  @click="lightWallpaperInput.click()"
                >
                  {{ $t('settings.selectWallpaper') }}
                </v-btn>
                <div v-if="lightWallpaperLocal" class="text-caption text-medium-emphasis mt-2">
                  {{ $t('settings.wallpaperSelected') }}
                </div>
              </div>
            </div>
          </div>

          <div class="settings-section mt-6">
            <div class="settings-section-title">{{ $t('settings.darkThemeBackground') }}</div>
            <div class="settings-section-body">
              <v-radio-group v-model="darkBackgroundTypeLocal" hide-details class="wallpaper-choice-group">
                <div class="wallpaper-choice">
                  <div
                    class="wallpaper-preview wallpaper-preview--dark"
                    role="img"
                    :aria-label="$t('settings.wallpaperPreviewDark')"
                  />
                  <v-radio :label="$t('settings.defaultBackground')" value="default" />
                </div>
                <div class="wallpaper-choice">
                  <div
                    class="wallpaper-preview wallpaper-preview--dark-custom"
                    :style="customWallpaperPreviewStyle('dark')"
                    role="img"
                    :aria-label="$t('settings.wallpaperPreviewCustomDark')"
                  />
                  <v-radio :label="$t('settings.customWallpaper')" value="custom" />
                </div>
              </v-radio-group>
              <div v-if="darkBackgroundTypeLocal === 'custom'" class="mt-3">
                <input
                  ref="darkWallpaperInput"
                  type="file"
                  accept=".jpg,.jpeg,image/jpeg"
                  style="display: none"
                  @change="uploadWallpaper($event, 'dark')"
                />
                <v-btn
                  color="primary"
                  prepend-icon="mdi-image-plus"
                  :loading="darkWallpaperUploading"
                  @click="darkWallpaperInput.click()"
                >
                  {{ $t('settings.selectWallpaper') }}
                </v-btn>
                <div v-if="darkWallpaperLocal" class="text-caption text-medium-emphasis mt-2">
                  {{ $t('settings.wallpaperSelected') }}
                </div>
              </div>
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
            <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-star</v-icon>
          {{ $t('settings.catalogGroup') }}
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <div class="settings-section">
            <div class="settings-section-title">
              {{ $t('settings.uploadCatalog') }}
            </div>

            <div class="settings-section-body">
              <v-file-input
                v-model="catalogFile"
                :label="$t('settings.catalogFileLabel')"
                accept=".csv"
                density="compact"
                prepend-icon="mdi-file-upload"
              ></v-file-input>

              <div class="text-caption mb-3">
                {{ $t('settings.catalogFormatHint') }}
              </div>

              <div v-if="catalogSources.length" class="mb-4">
                <div class="text-body-2 mb-2">{{ $t('settings.importedCatalogs') }}</div>
                <v-chip
                  v-for="source in catalogSources"
                  :key="source.id"
                  class="mr-2 mb-2"
                  color="primary"
                  variant="tonal"
                >
                  {{ source.display_name }} ({{ source.object_count }})
                </v-chip>
              </div>

              <div v-if="userCatalogSources.length" class="mb-4">
                <div class="text-body-2 mb-2">{{ $t('settings.userCatalogColors') }}</div>
                <v-row dense>
                  <v-col
                    v-for="source in userCatalogSources"
                    :key="source.id"
                    cols="12"
                    sm="6"
                  >
                    <div class="catalog-color-row">
                      <div class="catalog-color-name">
                        <span
                          class="catalog-color-swatch"
                          :style="{ backgroundColor: catalogColor(source.code) }"
                        ></span>
                        <span>{{ source.display_name }} ({{ source.object_count }})</span>
                      </div>
                      <label class="catalog-color-picker" :aria-label="$t('settings.catalogColor')">
                        <input
                          type="color"
                          :value="catalogColor(source.code)"
                          @input="setCatalogColor(source.code, $event.target.value)"
                        />
                      </label>
                      <v-btn
                        icon="mdi-restore"
                        variant="text"
                        size="small"
                        :aria-label="$t('settings.resetCatalogColor')"
                        @click="resetCatalogColor(source.code)"
                      />
                    </div>
                  </v-col>
                </v-row>
              </div>

              <v-btn
                color="primary"
                :loading="uploading"
                :disabled="!catalogFile"
                @click="uploadCatalog"
              >
                {{ $t('settings.upload') }}
              </v-btn>
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-cog</v-icon>
          {{ $t('settings.systemGroup') }}
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <div class="settings-section">
            <div class="settings-section-title">
              {{ $t('settings.versions') }}
            </div>

            <div class="settings-section-body">
              <div class="text-caption mt-2 settings-version-list">
                <div>{{ $t('settings.backendVersion') }}: {{ backendVersion }}</div>
                <div>{{ $t('settings.apiVersion') }}: {{ apiVersion }}</div>
                <div>{{ $t('settings.frontendVersion') }}: {{ frontendVersion }}</div>
              </div>

              <v-row class="mt-6">
                <v-col class="d-flex justify-center ga-4">
                  <v-btn color="primary" @click="exportSettings">
                    <v-icon left>mdi-export</v-icon>
                    {{ $t('settings.saveSettings') }}
                  </v-btn>

                  <v-btn color="secondary" @click="triggerImport">
                    <v-icon left>mdi-import</v-icon>
                    {{ $t('settings.restoreSettings') }}
                  </v-btn>

                  <input
                    ref="importFileInput"
                    type="file"
                    style="display: none"
                    accept=".json"
                    @change="importSettings"
                  />
                </v-col>
              </v-row>
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-code-tags</v-icon>
          {{ $t('settings.technologiesAndSourcesGroup') }}
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <div class="resource-section">
            <div class="settings-section-title">{{ $t('settings.usedTechnologies') }}</div>
            <div class="resource-grid mt-3">
              <CardType1
                v-for="technology in technologyItems"
                :key="technology.title"
                :title="technology.title"
                :description="technology.description"
                :icon="technology.icon"
                :href="technology.url"
              />
            </div>
          </div>

          <div class="resource-section mt-6">
            <div class="settings-section-title">{{ $t('settings.dependencies') }}</div>
            <div class="dependency-groups mt-3">
              <div
                v-for="group in dependencyGroups"
                :key="group.key"
                class="dependency-group"
              >
                <div class="dependency-group-header">
                  <div class="dependency-group-title">{{ group.title }}</div>
                  <div class="dependency-group-source">{{ group.source }}</div>
                </div>
                <div class="dependency-list">
                  <div
                    v-for="dependency in group.items"
                    :key="`${group.key}-${dependency.name}`"
                    class="dependency-item"
                  >
                    <span class="dependency-name">{{ dependency.name }}</span>
                    <span class="dependency-version">{{ dependency.version }}</span>
                  </div>
                </div>
              </div>
            </div>
            <div v-if="!dependencyGroups.length" class="source-note mt-3">
              <v-icon icon="mdi-information-outline" size="18" />
              {{ $t('settings.dependenciesUnavailable') }}
            </div>
          </div>

          <div class="resource-section mt-6">
            <div class="settings-section-title">{{ $t('settings.dataSources') }}</div>
            <div class="source-list mt-3">
              <CardType2
                v-for="source in dataSourceItems"
                :key="source.title"
                :title="source.title"
                :description="source.description"
                :icon="source.icon"
                :links="[
                  {
                    href: source.sourceUrl,
                    icon: 'mdi-database-outline',
                    label: $t('settings.sourcePage')
                  },
                  {
                    href: source.rightsUrl,
                    icon: 'mdi-scale-balance',
                    label: $t('settings.rightsAndLicense')
                  }
                ]"
              />
            </div>
            <div class="source-note mt-3">
              <v-icon icon="mdi-information-outline" size="18" />
              {{ $t('settings.sourceRightsNote') }}
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-puzzle</v-icon>
          {{ $t('settings.pluginsGroup') }}
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <PluginMount zone="settings" show-missing class="settings-plugin-mount">
            <template #empty>
              <div v-if="pluginsLoaded && !installedPlugins.length" class="text-body-2 text-medium-emphasis">
                {{ $t('settings.noInstalledPlugins') }}
              </div>
            </template>
          </PluginMount>
          <div v-if="installedPlugins.length" class="plugin-management">
            <div class="plugin-list-header">
              <span>{{ $t('settings.pluginName') }}</span>
              <span>{{ $t('settings.pluginVersion') }}</span>
              <span class="plugin-settings-heading">{{ $t('settings.pluginSettings') }}</span>
              <span class="plugin-switch-heading">{{ $t('settings.pluginEnabled') }}</span>
            </div>
            <div class="plugin-list">
              <div
                v-for="plugin in installedPlugins"
                :key="plugin.name"
                class="plugin-list-row"
              >
                <span class="plugin-list-name-cell">
                  <span class="plugin-list-name">{{ plugin.display_name || plugin.name }}</span>
                  <span v-if="showPluginTechnicalName(plugin)" class="plugin-technical-name">
                    {{ plugin.name }}
                  </span>
                  <span
                    v-if="pluginFrontendIssueLabel(plugin)"
                    class="plugin-frontend-issue-badge"
                  >
                    <v-icon icon="mdi-alert-circle-outline" size="12" />
                    {{ pluginFrontendIssueLabel(plugin) }}
                  </span>
                  <span v-if="plugin.restart_required" class="plugin-restart-badge">
                    <v-icon icon="mdi-restart" size="12" />
                    {{ $t('settings.pluginRestartRequired') }}
                  </span>
                </span>
                <span class="plugin-list-version">{{ plugin.version || '—' }}</span>
                <v-btn
                  v-if="plugin.settings"
                  icon="mdi-cog-outline"
                  color="primary"
                  variant="tonal"
                  size="small"
                  class="plugin-settings-button"
                  :aria-label="`${plugin.display_name || plugin.name}: ${$t('settings.pluginSettings')}`"
                  @click="openPluginSettings(plugin)"
                />
                <span v-else />
                <Switch
                  v-model="plugin.enabled"
                  :aria-label="`${plugin.display_name || plugin.name}: ${$t('settings.pluginEnabled')}`"
                  color="primary"
                  hide-details
                  :disabled="pluginUpdating.has(plugin.name)"
                  @update:model-value="setPluginEnabled(plugin, $event)"
                />
              </div>
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>


      <v-expansion-panel>
        <v-expansion-panel-title>
          <v-icon left class="mr-2">mdi-bug-outline</v-icon>
          {{ $t('settings.bugReportGroup') }}
        </v-expansion-panel-title>
        <v-expansion-panel-text>
          <div class="settings-section bug-report-form">
            <div class="settings-section-body">
              <v-form ref="bugReportForm">
              <v-row>
                <v-col cols="12" md="6">
                  <v-text-field
                    v-model="bugReportName"
                    :label="$t('settings.bugReportName')"
                    :rules="[bugReportRequiredRule]"
                    variant="outlined"
                    autocomplete="name"
                    hide-details="auto"
                    class="bug-report-field"
                    required
                  />
                </v-col>
                <v-col cols="12" md="6">
                  <v-text-field
                    v-model="bugReportEmail"
                    :label="$t('settings.bugReportEmail')"
                    :rules="[bugReportRequiredRule, bugReportEmailRule]"
                    variant="outlined"
                    type="email"
                    autocomplete="email"
                    hide-details="auto"
                    class="bug-report-field"
                    required
                  />
                </v-col>
                <v-col cols="12">
                  <v-textarea
                    v-model="bugReportDescription"
                    :label="$t('settings.bugReportDescription')"
                    :rules="[bugReportRequiredRule]"
                    variant="outlined"
                    rows="5"
                    auto-grow
                    hide-details="auto"
                    class="bug-report-field"
                    required
                  />
                </v-col>
                <v-col cols="12">
                  <v-btn color="primary" prepend-icon="mdi-email-outline" @click="openBugReportEmail">
                    {{ $t('settings.bugReportSend') }}
                  </v-btn>
                  <div class="bug-report-note text-caption text-medium-emphasis mt-3">
                    {{ $t('settings.bugReportMailClientHint') }}
                    <a :href="`mailto:${bugReportRecipientEmail}`">{{ bugReportRecipientEmail }}</a>
                    {{ $t('settings.bugReportMailClientHintSuffix') }}
                  </div>
                </v-col>
              </v-row>
              </v-form>
            </div>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>




    </v-expansion-panels>

    <PluginMount
      v-if="pluginSettingsTarget"
      zone="plugin_settings"
      :plugin-name="pluginSettingsTarget.name || ''"
      :context="pluginSettingsContext"
      show-missing
    >
      <template #empty>
        <v-alert type="error" variant="tonal">
          {{ $t('settings.pluginSettingsUnavailable') }}
        </v-alert>
      </template>
    </PluginMount>
  </v-container>
</template>

<script setup>
import { ref, shallowRef, watch, inject, onMounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import axios from 'axios'
import { useSettingsStore } from '../stores/settingsStore'
import { useThemeStore } from '../stores/themeStore'
import { useLocaleStore } from '../stores/localeStore'
import ColorPickerSwatch from '../components/ColorPickerSwatch.vue'
import CardType1 from '../components/elements/CardType1.vue'
import CardType2 from '../components/elements/CardType2.vue'
import Select from '../components/elements/Select.vue'
import Slider from '../components/elements/Slider.vue'
import Switch from '../components/elements/Switch.vue'
import { FRONTEND_VERSION } from '../version'


import PluginMount from '../plugins/PluginMount.vue'
import { pluginFrontendIssues } from '../plugins/pluginManager'

const { t } = useI18n()
const settingsStore = useSettingsStore()
const themeStore = useThemeStore()
const localeStore = useLocaleStore()
const showToast = inject('showToast')

const technologyItems = computed(() => [
  { title: 'Python', description: t('settings.techPython'), icon: 'mdi-language-python', url: 'https://www.python.org/' },
  { title: 'JavaScript / HTML / CSS', description: t('settings.techWebPlatform'), icon: 'mdi-language-javascript', url: 'https://developer.mozilla.org/docs/Web' },
  { title: 'Vue.js', description: t('settings.techVue'), icon: 'mdi-vuejs', url: 'https://vuejs.org/' },
  { title: 'Vuetify', description: t('settings.techVuetify'), icon: 'mdi-vuetify', url: 'https://vuetifyjs.com/' },
  { title: 'Material Design Icons', description: t('settings.techMdi'), icon: 'mdi-material-design', url: 'https://pictogrammers.com/library/mdi/' },
  { title: 'Pinia', description: t('settings.techPinia'), icon: 'mdi-database-cog-outline', url: 'https://pinia.vuejs.org/' },
  { title: 'FastAPI', description: t('settings.techFastApi'), icon: 'mdi-api', url: 'https://fastapi.tiangolo.com/' },
  { title: 'SQLAlchemy', description: t('settings.techSqlAlchemy'), icon: 'mdi-database-outline', url: 'https://www.sqlalchemy.org/' },
  { title: 'D3-Celestial', description: t('settings.techCelestial'), icon: 'mdi-star-four-points-outline', url: 'https://github.com/ofrohn/d3-celestial' },
  { title: 'OpenFreeMap', description: t('settings.techOpenFreeMap'), icon: 'mdi-map-outline', url: 'https://openfreemap.org/' },
  { title: 'ChatGPT (OpenAI)', description: t('settings.techChatGpt'), icon: 'mdi-creation-outline', url: 'https://openai.com/chatgpt' }
])

const dataSourceItems = computed(() => [
  {
    title: 'NASA SkyView',
    description: t('settings.sourceSkyView'),
    icon: 'mdi-telescope',
    sourceUrl: 'https://skyview.gsfc.nasa.gov/current/cgi/titlepage.pl',
    rightsUrl: 'https://skyview.gsfc.nasa.gov/current/help/faq.html'
  },
  {
    title: 'TESS',
    description: t('settings.sourceTess'),
    icon: 'mdi-satellite-variant',
    sourceUrl: 'https://heasarc.gsfc.nasa.gov/docs/tess/data-products.html',
    rightsUrl: 'https://archive.stsci.edu/publishing/data-use'
  },
  {
    title: 'Mellinger Red',
    description: t('settings.sourceMellinger'),
    icon: 'mdi-panorama-variant-outline',
    sourceUrl: 'https://skyview.gsfc.nasa.gov/blog/index.php/2009/12/16/mellinger-optical-survey/index.html',
    rightsUrl: 'https://skyview.gsfc.nasa.gov/current/help/faq.html'
  },
  {
    title: 'VIIRS Nighttime Lights',
    description: t('settings.sourceEogVnl'),
    icon: 'mdi-weather-night',
    sourceUrl: 'https://eogdata.mines.edu/products/vnl/',
    rightsUrl: 'https://eogdata.mines.edu/files/EOG_products_CC_License.pdf'
  }
])

// ========== Съёмочная сессия ==========
const lightColor = ref(settingsStore.hoverLightColor)
const darkColor = ref(settingsStore.hoverDarkColor)
const itemsPerPage = ref(settingsStore.itemsPerPage)

const backendVersion = ref('')
const apiVersion = ref('')
const frontendVersion = ref(FRONTEND_VERSION)
const dependencyGroups = ref([])
const installedPlugins = ref([])
const pluginsLoaded = ref(false)
const pluginUpdating = ref(new Set())
const pluginSettingsTarget = shallowRef(null)
function closePluginSettings() {
  pluginSettingsTarget.value = null
}

const pluginSettingsContext = {
  notify: (message, kind) => showToast?.(message, kind),
  closeSettings: closePluginSettings
}

const duplicatePluginDisplayNames = computed(() => {
  const counts = new Map()
  for (const plugin of installedPlugins.value) {
    const displayName = String(plugin.display_name || plugin.name || '').trim().toLocaleLowerCase()
    counts.set(displayName, (counts.get(displayName) || 0) + 1)
  }
  return new Set([...counts].filter(([, count]) => count > 1).map(([name]) => name))
})

function showPluginTechnicalName(plugin) {
  const displayName = String(plugin.display_name || plugin.name || '').trim().toLocaleLowerCase()
  return duplicatePluginDisplayNames.value.has(displayName) || Boolean(pluginFrontendIssues.value[plugin.name])
}

function pluginFrontendIssueLabel(plugin) {
  const issue = pluginFrontendIssues.value[plugin.name]
  if (!issue) return ''
  if (issue.code === 'route_path_conflict') {
    return t('settings.pluginRoutePathConflict', { route: issue.value })
  }
  if (issue.code === 'route_name_conflict') {
    return t('settings.pluginRouteNameConflict', { route: issue.value })
  }
  return t('settings.pluginFrontendLoadFailed')
}

function openPluginSettings(plugin) {
  pluginSettingsTarget.value = plugin
}

// ========== Интерфейс: фон карточек ==========
const cardBgLightColor = ref(settingsStore.cardBgLightColor)
const cardBgDarkColor = ref(settingsStore.cardBgDarkColor)



//========= Репот багов ==========

const bugReportName = ref('')
const bugReportEmail = ref('')
const bugReportDescription = ref('')
const bugReportForm = ref(null)
const bugReportRecipientEmail = 'astrologer2608@hotmail.com'
const bugReportRequiredRule = value => Boolean(value?.trim()) || t('validation.required')
const bugReportEmailRule = value => {
  if (!value?.trim()) return true
  return /^[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+$/.test(value.trim()) || t('validation.invalidEmail')
}

watch(lightColor, (newColor) => {
  if (newColor) {
    settingsStore.setHoverLightColor(newColor)
    showToast?.(t('settings.colorChanged'), 'success')
  }
})
watch(darkColor, (newColor) => {
  if (newColor) {
    settingsStore.setHoverDarkColor(newColor)
    showToast?.(t('settings.colorChanged'), 'success')
  }
})
watch(itemsPerPage, (val) => {
  settingsStore.setItemsPerPage(val)
  showToast?.(t('settings.itemsPerPageChanged'), 'success')
})


watch(cardBgLightColor, (newColor) => {
  if (newColor) {
    settingsStore.setCardBgLightColor(newColor)
    showToast?.(t('settings.colorChanged'), 'success')
  }
})
watch(cardBgDarkColor, (newColor) => {
  if (newColor) {
    settingsStore.setCardBgDarkColor(newColor)
    showToast?.(t('settings.colorChanged'), 'success')
  }
})


// ========== Календарь ==========
const firstDayOfWeek = ref(localStorage.getItem('firstDayOfWeek') || 1)
const weekDays = [
  { title: t('settings.monday'), value: 1 },
  { title: t('settings.sunday'), value: 0 }
]
const showWeekNumbers = ref(localStorage.getItem('c') === 'true')

watch(firstDayOfWeek, (val) => {
  localStorage.setItem('firstDayOfWeek', val)
})
watch(showWeekNumbers, (val) => {
  localStorage.setItem('showWeekNumbers', val)
})

// ========== Карта засветки ==========
const lightMapOpacityLocal = ref(settingsStore.lightMapOpacity ?? 0.7)
const showMarkersOnMapLocal = ref(settingsStore.showMarkersOnMap)
const lightPollutionFileInput = ref(null)
const lightPollutionMapUploading = ref(false)
const lightPollutionMapUploadProgress = ref(0)
const lightPollutionMapDownloadUrl = 'https://eogdata.mines.edu/nighttime_light/annual/v22/2025/'
const lightPollutionMapStatus = ref({
  exists: false,
  filename: 'lightpollution.tif',
  size: 0,
  updated_at: null
})
const skyMapStarLimitLocal = ref(settingsStore.skyMapStarLimit)
const skyMapShowGridLocal = ref(settingsStore.skyMapShowGrid)
const skyMapShowConstellationsLocal = ref(settingsStore.skyMapShowConstellations)
const skyMapShowConstellationBoundsLocal = ref(settingsStore.skyMapShowConstellationBounds)
const skyMapShowDSOLocal = ref(settingsStore.skyMapShowDSO)
const skyMapShowStarLabelsLocal = ref(settingsStore.skyMapShowStarLabels)
const skyMapShowDSOLabelsLocal = ref(settingsStore.skyMapShowDSOLabels)
const skyMapShowPlanetsLocal = ref(settingsStore.skyMapShowPlanets)
const skyMapAnimatePlanetsLocal = ref(settingsStore.skyMapAnimatePlanets)
const skyMapShowCapturedTargetsLocal = ref(settingsStore.skyMapShowCapturedTargets)
const skyMapImageSurveyLocal = ref(settingsStore.skyMapImageSurvey)
const skyMapAutoShowImageOnSearchLocal = ref(settingsStore.skyMapAutoShowImageOnSearch)
const skyMapPhotoLongPressMsLocal = ref(settingsStore.skyMapPhotoLongPressMs)
const skyMapVisibleCatalogsLocal = ref(settingsStore.skyMapVisibleCatalogs)
const padDatePart = value => String(value).padStart(2, '0')
const currentLocalDateTime = () => {
  const now = new Date()
  return [
    now.getFullYear(),
    padDatePart(now.getMonth() + 1),
    padDatePart(now.getDate())
  ].join('-') + `T${padDatePart(now.getHours())}:${padDatePart(now.getMinutes())}`
}
const skyMapDateTimeLocal = ref(settingsStore.skyMapDateTime || currentLocalDateTime())
const skyMapStarLimits = [
  { title: '+6.0m', value: 6 },
  { title: '+8.0m', value: 8 },
  { title: '+14.0m', value: 14 }
]
const skyMapImageSurveys = [
  { title: 'TESS', value: 'tess' },
  { title: 'Mellinger Red', value: 'mellinger_red' }
]

watch(lightMapOpacityLocal, (val) => {
  if (typeof val === 'number' && !isNaN(val)) {
    settingsStore.setLightMapOpacity(val)
    showToast?.(t('settings.lightMapOpacityChanged'), 'success')
  }
})
watch(showMarkersOnMapLocal, (val) => {
  settingsStore.setShowMarkersOnMap(val)
  showToast?.(t('settings.markersToggleSuccess'), 'success')
})

async function fetchLightPollutionMapStatus() {
  try {
    const response = await axios.get('/api/v1/light-pollution/status')
    lightPollutionMapStatus.value = {
      ...lightPollutionMapStatus.value,
      ...response.data
    }
  } catch (error) {
    console.error('Failed to check light pollution map', error)
    lightPollutionMapStatus.value = {
      ...lightPollutionMapStatus.value,
      exists: false
    }
  }
}

function triggerLightPollutionMapSelect() {
  lightPollutionFileInput.value?.click()
}

async function uploadLightPollutionMap(event) {
  const file = event.target.files?.[0]
  if (!file) return

  const formData = new FormData()
  formData.append('file', file)
  lightPollutionMapUploading.value = true
  lightPollutionMapUploadProgress.value = 0

  try {
    const response = await axios.post('/api/v1/light-pollution/map-file', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (progressEvent) => {
        if (!progressEvent.total) return
        lightPollutionMapUploadProgress.value = Math.min(
          100,
          Math.round((progressEvent.loaded * 100) / progressEvent.total)
        )
      }
    })
    lightPollutionMapStatus.value = {
      ...lightPollutionMapStatus.value,
      ...response.data
    }
    showToast?.(t('settings.lightPollutionMapUploadSuccess'), 'success')
  } catch (error) {
    console.error('Failed to upload light pollution map', error)
    showToast?.(t('settings.lightPollutionMapUploadError'), 'error')
  } finally {
    lightPollutionMapUploading.value = false
    lightPollutionMapUploadProgress.value = 0
    event.target.value = ''
  }
}

watch(skyMapStarLimitLocal, settingsStore.setSkyMapStarLimit)
watch(skyMapShowGridLocal, settingsStore.setSkyMapShowGrid)
watch(skyMapShowConstellationsLocal, settingsStore.setSkyMapShowConstellations)
watch(skyMapShowConstellationBoundsLocal, settingsStore.setSkyMapShowConstellationBounds)
watch(skyMapShowDSOLocal, settingsStore.setSkyMapShowDSO)
watch(skyMapShowStarLabelsLocal, settingsStore.setSkyMapShowStarLabels)
watch(skyMapShowDSOLabelsLocal, settingsStore.setSkyMapShowDSOLabels)
watch(skyMapShowPlanetsLocal, settingsStore.setSkyMapShowPlanets)
watch(skyMapAnimatePlanetsLocal, settingsStore.setSkyMapAnimatePlanets)
watch(skyMapShowCapturedTargetsLocal, settingsStore.setSkyMapShowCapturedTargets)
watch(skyMapImageSurveyLocal, settingsStore.setSkyMapImageSurvey)
watch(skyMapAutoShowImageOnSearchLocal, settingsStore.setSkyMapAutoShowImageOnSearch)
watch(skyMapPhotoLongPressMsLocal, settingsStore.setSkyMapPhotoLongPressMs)
watch(skyMapVisibleCatalogsLocal, settingsStore.setSkyMapVisibleCatalogs, { deep: true })
watch(skyMapDateTimeLocal, (value) => {
  if (value) settingsStore.setSkyMapDateTime(value)
})

// ========== Интерфейс ==========
const cardAnimation = ref(localStorage.getItem('cardAnimation') !== 'false')
watch(cardAnimation, (val) => {
  localStorage.setItem('cardAnimation', val)
  const cards = document.querySelectorAll('.session-card')
  if (val) {
    cards.forEach(card => card.classList.add('animated'))
  } else {
    cards.forEach(card => card.classList.remove('animated'))
  }
})

const pageBgLightColor = ref(settingsStore.pageBgLightColor)
const pageBgDarkColor = ref(settingsStore.pageBgDarkColor)
const lightBackgroundTypeLocal = ref(settingsStore.lightBackgroundType)
const darkBackgroundTypeLocal = ref(settingsStore.darkBackgroundType)
const lightWallpaperLocal = ref(settingsStore.lightWallpaper)
const darkWallpaperLocal = ref(settingsStore.darkWallpaper)
const lightWallpaperInput = ref(null)
const darkWallpaperInput = ref(null)
const lightWallpaperUploading = ref(false)
const darkWallpaperUploading = ref(false)
const lightWallpaperVersion = ref(settingsStore.lightWallpaperVersion)
const darkWallpaperVersion = ref(settingsStore.darkWallpaperVersion)

function customWallpaperPreviewStyle(theme) {
  const wallpaper = theme === 'light'
    ? lightWallpaperLocal.value
    : darkWallpaperLocal.value
  if (!wallpaper) return {}

  const safeFilename = encodeURIComponent(wallpaper.trim())
  const version = theme === 'light'
    ? lightWallpaperVersion.value
    : darkWallpaperVersion.value
  const versionQuery = version ? `?v=${encodeURIComponent(version)}` : ''
  return {
    backgroundImage: `url("/api/v1/wallpapers/file/${safeFilename}${versionQuery}")`
  }
}

watch(pageBgLightColor, (newColor) => {
  if (newColor) {
    settingsStore.setPageBgLightColor(newColor)
    showToast?.(t('settings.colorChanged'), 'success')
  }
})
watch(pageBgDarkColor, (newColor) => {
  if (newColor) {
    settingsStore.setPageBgDarkColor(newColor)
    showToast?.(t('settings.colorChanged'), 'success')
  }
})
watch(lightBackgroundTypeLocal, value => handleBackgroundTypeChange('light', value))
watch(darkBackgroundTypeLocal, value => handleBackgroundTypeChange('dark', value))

async function savedWallpaperExists(filename) {
  try {
    const response = await axios.get('/api/v1/wallpapers/exists', {
      params: { filename }
    })
    return response.data.exists
  } catch (error) {
    console.error('Failed to check wallpaper', error)
    return true
  }
}

function clearSavedWallpaper(theme) {
  if (theme === 'light') {
    lightWallpaperLocal.value = ''
    lightWallpaperVersion.value = ''
    settingsStore.setLightWallpaper('')
    settingsStore.setLightWallpaperVersion('')
  } else {
    darkWallpaperLocal.value = ''
    darkWallpaperVersion.value = ''
    settingsStore.setDarkWallpaper('')
    settingsStore.setDarkWallpaperVersion('')
  }
}

async function validateSavedWallpaper(theme, showMissingToast = true) {
  const filename = theme === 'light'
    ? lightWallpaperLocal.value
    : darkWallpaperLocal.value
  if (!filename || await savedWallpaperExists(filename)) return true

  clearSavedWallpaper(theme)
  if (showMissingToast) {
    showToast?.(t('settings.wallpaperNotFound'), 'error')
  }
  return false
}

async function handleBackgroundTypeChange(theme, value) {
  if (value === 'custom') {
    await validateSavedWallpaper(theme)
  }
  if (theme === 'light') {
    settingsStore.setLightBackgroundType(value)
  } else {
    settingsStore.setDarkBackgroundType(value)
  }
}

async function uploadWallpaper(event, theme) {
  const file = event.target.files?.[0]
  if (!file) return

  const uploadingState = theme === 'light'
    ? lightWallpaperUploading
    : darkWallpaperUploading
  uploadingState.value = true

  const formData = new FormData()
  formData.append('theme', theme)
  formData.append('file', file)

  try {
    const response = await axios.post('/api/v1/wallpapers', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    const filename = response.data.filename
    await preloadWallpaper(response.data.url)
    if (theme === 'light') {
      lightWallpaperLocal.value = filename
      lightWallpaperVersion.value = response.data.version
      settingsStore.setLightWallpaper(filename)
      settingsStore.setLightWallpaperVersion(response.data.version)
      lightBackgroundTypeLocal.value = 'custom'
    } else {
      darkWallpaperLocal.value = filename
      darkWallpaperVersion.value = response.data.version
      settingsStore.setDarkWallpaper(filename)
      settingsStore.setDarkWallpaperVersion(response.data.version)
      darkBackgroundTypeLocal.value = 'custom'
    }
    themeStore.updateActiveTheme()
    showToast?.(t('settings.wallpaperUploadSuccess'), 'success')
  } catch (error) {
    console.error('Failed to upload wallpaper', error)
    showToast?.(t('settings.wallpaperUploadError'), 'error')
  } finally {
    uploadingState.value = false
    event.target.value = ''
  }
}

function preloadWallpaper(url) {
  return new Promise((resolve, reject) => {
    const image = new Image()
    image.onload = resolve
    image.onerror = reject
    image.src = url
  })
}

// ========== Системные ==========
const catalogFile = ref(null)
const catalogSources = ref([])
const uploading = ref(false)
const SYSTEM_CATALOG_CODES = new Set(['M', 'NGC', 'IC'])
const DEFAULT_USER_CATALOG_COLOR = '#38bdf8'
const userCatalogSources = computed(() => catalogSources.value.filter(source => {
  const code = normalizeCatalogCode(source.code || source.display_name)
  return code && !SYSTEM_CATALOG_CODES.has(code)
}))

function normalizeCatalogCode(value) {
  return String(value || '').trim().toUpperCase()
}

const allCatalogCodes = computed(() => {
  return catalogSources.value
    .map(source => normalizeCatalogCode(source.code))
    .filter(Boolean)
})

function effectiveVisibleCatalogs() {
  return Array.isArray(skyMapVisibleCatalogsLocal.value)
    ? skyMapVisibleCatalogsLocal.value
    : allCatalogCodes.value
}

function skyMapCatalogVisible(catalogCode) {
  const code = normalizeCatalogCode(catalogCode)
  return effectiveVisibleCatalogs().includes(code)
}

function setSkyMapCatalogVisible(catalogCode, visible) {
  const code = normalizeCatalogCode(catalogCode)
  if (!code) return
  const nextVisible = new Set(effectiveVisibleCatalogs())
  if (visible) nextVisible.add(code)
  else nextVisible.delete(code)
  skyMapVisibleCatalogsLocal.value = allCatalogCodes.value.filter(item => nextVisible.has(item))
}

function catalogColor(catalogCode) {
  const code = normalizeCatalogCode(catalogCode)
  return settingsStore.skyMapCatalogColors?.[code] || DEFAULT_USER_CATALOG_COLOR
}

function setCatalogColor(catalogCode, color) {
  settingsStore.setSkyMapCatalogColor(catalogCode, color)
}

function resetCatalogColor(catalogCode) {
  settingsStore.resetSkyMapCatalogColor(catalogCode)
}

async function fetchCatalogSources() {
  try {
    const response = await axios.get('/api/v1/catalog/sources')
    catalogSources.value = response.data
  } catch (error) {
    console.error('Failed to load catalog sources', error)
  }
}

async function uploadCatalog() {
  if (!catalogFile.value) return
  const formData = new FormData()
  formData.append('file', catalogFile.value)
  uploading.value = true
  try {
    await axios.post('/api/v1/catalog/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    showToast?.(t('settings.catalogUploadSuccess'), 'success')
    catalogFile.value = null
    await fetchCatalogSources()
  } catch (error) {
    console.error(error)
    const detail = error.response?.data?.detail
    if (detail?.code === 'catalog_objects_already_exist' || detail?.code === 'catalog_file_duplicate_numbers') {
      const visibleObjects = detail.objects.slice(0, 10).join(', ')
      const remainingCount = detail.objects.length - 10
      const objectSummary = remainingCount > 0
        ? `${visibleObjects} … (+${remainingCount})`
        : visibleObjects
      const messageKey = detail.code === 'catalog_file_duplicate_numbers'
        ? 'settings.catalogFileDuplicateNumbers'
        : 'settings.catalogNumbersAlreadyExist'
      showToast?.(t(messageKey, {
        objects: objectSummary
      }), 'error')
    } else {
      const errorMessage = typeof detail === 'string'
        ? detail
        : t('settings.catalogUploadError')
      showToast?.(errorMessage, 'error')
    }
  } finally {
    uploading.value = false
  }
}

// ========== Сброс групп ==========
function resetSessionSettings() {
  lightColor.value = 'rgba(255, 200, 150, 0.15)'
  darkColor.value = 'rgba(0, 0, 0, 0.1)'
  cardBgLightColor.value = '#ffffff'   // новое
  cardBgDarkColor.value = '#1e1e1e'   // новое
  itemsPerPage.value = 6
  showToast?.(t('settings.sessionReset'), 'success')
}
function resetCalendarSettings() {
  firstDayOfWeek.value = 1
  showWeekNumbers.value = false
  showToast?.(t('settings.calendarReset'), 'success')
}
function resetLightMapSettings() {
  lightMapOpacityLocal.value = 0.7
  showMarkersOnMapLocal.value = true
  showToast?.(t('settings.lightMapReset'), 'success')
}
function resetSkyMapSettings() {
  skyMapStarLimitLocal.value = 6
  skyMapShowGridLocal.value = true
  skyMapShowConstellationsLocal.value = true
  skyMapShowConstellationBoundsLocal.value = true
  skyMapShowDSOLocal.value = true
  skyMapShowStarLabelsLocal.value = false
  skyMapShowDSOLabelsLocal.value = false
  skyMapShowPlanetsLocal.value = true
  skyMapAnimatePlanetsLocal.value = false
  skyMapShowCapturedTargetsLocal.value = true
  skyMapImageSurveyLocal.value = 'tess'
  skyMapAutoShowImageOnSearchLocal.value = true
  skyMapPhotoLongPressMsLocal.value = 300
  skyMapVisibleCatalogsLocal.value = null
  skyMapDateTimeLocal.value = currentLocalDateTime()
  showToast?.(t('settings.skyMapReset'), 'success')
}
function resetInterfaceSettings() {
  cardAnimation.value = true
  pageBgLightColor.value = '#ffffff'
  pageBgDarkColor.value = '#1e1e1e'
  lightBackgroundTypeLocal.value = 'default'
  darkBackgroundTypeLocal.value = 'default'
  showToast?.(t('settings.interfaceReset'), 'success')
}

// ========== ЭКСПОРТ ВСЕХ НАСТРОЕК ==========
function exportSettings() {
  const settingsKeys = [
    'themeMode',
    'hoverLightColor',
    'hoverDarkColor',
    'pageBgLightColor',
    'pageBgDarkColor',
    'lightBackgroundType',
    'darkBackgroundType',
    'lightWallpaper',
    'darkWallpaper',
    'lightWallpaperVersion',
    'darkWallpaperVersion',
    'itemsPerPage',
    'firstDayOfWeek',
    'showWeekNumbers',
    'lightMapOpacity',
    'showMarkersOnMap',
    'skyMapStarLimit',
    'skyMapShowGrid',
    'skyMapShowConstellations',
    'skyMapShowConstellationBounds',
    'skyMapShowDSO',
    'skyMapShowStarLabels',
    'skyMapShowDSOLabels',
    'skyMapShowPlanets',
    'skyMapAnimatePlanets',
    'skyMapImageSurvey',
    'skyMapAutoShowImageOnSearch',
    'skyMapPhotoLongPressMs',
    'skyMapDateTime',
    'skyMapCatalogColors',
    'skyMapCenter',
    'skyMapZoom',
    'cardAnimation',
    'locale'
  ]
  const settings = {}
  settingsKeys.forEach(key => {
    const value = localStorage.getItem(key)
    if (value !== null) settings[key] = value
  })
  settings.locale = localeStore.currentLocale

  const dataStr = JSON.stringify(settings, null, 2)
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `astrologer_settings_${new Date().toISOString().slice(0,19)}.json`
  a.click()
  URL.revokeObjectURL(url)
  showToast?.('Настройки сохранены в файл', 'success')
}

// ========== ИМПОРТ НАСТРОЕК ==========
const importFileInput = ref(null)

function triggerImport() {
  importFileInput.value.click()
}

async function importSettings(event) {
  const file = event.target.files[0]
  if (!file) return
  try {
    const text = await file.text()
    const settings = JSON.parse(text)
    Object.entries(settings).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        localStorage.setItem(key, value)
      }
    })
    showToast?.('Настройки восстановлены. Страница будет перезагружена.', 'success')
    setTimeout(() => {
      window.location.reload()
    }, 1000)
  } catch (err) {
    console.error(err)
    showToast?.('Ошибка при восстановлении настроек: неверный формат файла', 'error')
  } finally {
    event.target.value = ''
  }
}

async function fetchVersions() {
  try {
    const res = await axios.get('/api/v1/version/')
    backendVersion.value = res.data.backend
    apiVersion.value = res.data.api
  } catch (err) {
    console.error('Failed to load versions', err)
    backendVersion.value = '—'
    apiVersion.value = '—'
  }
}

async function fetchDependencies() {
  try {
    const res = await axios.get('/api/v1/version/dependencies')
    dependencyGroups.value = Array.isArray(res.data?.groups) ? res.data.groups : []
  } catch (err) {
    console.error('Failed to load dependencies', err)
    dependencyGroups.value = []
  }
}

async function fetchPlugins() {
  try {
    const res = await axios.get('/api/v1/plugins/')
    installedPlugins.value = Array.isArray(res.data) ? res.data : []
  } catch (err) {
    console.error('Failed to load plugins', err)
    installedPlugins.value = []
  } finally {
    pluginsLoaded.value = true
  }
}

async function setPluginEnabled(plugin, enabled) {
  const previousEnabled = !enabled
  pluginUpdating.value = new Set(pluginUpdating.value).add(plugin.name)
  try {
    const res = await axios.patch(`/api/v1/plugins/${encodeURIComponent(plugin.name)}/enabled`, { enabled })
    plugin.enabled = res.data.enabled
    plugin.runtime_enabled = res.data.runtime_enabled
    plugin.restart_required = res.data.restart_required
    showToast?.(
      t(plugin.restart_required ? 'settings.pluginRestartNotice' : 'settings.pluginRestartCancelled'),
      plugin.restart_required ? 'info' : 'success'
    )
  } catch (err) {
    plugin.enabled = previousEnabled
    console.error('Failed to update plugin state', err)
    showToast?.(t('settings.pluginUpdateFailed'), 'error')
  } finally {
    const updating = new Set(pluginUpdating.value)
    updating.delete(plugin.name)
    pluginUpdating.value = updating
  }
}

onMounted(async () => {
  const cards = document.querySelectorAll('.session-card')
  if (cardAnimation.value) {
    cards.forEach(card => card.classList.add('animated'))
  } else {
    cards.forEach(card => card.classList.remove('animated'))
  }
  fetchVersions()
  fetchDependencies()
  fetchPlugins()
  fetchLightPollutionMapStatus()
  fetchCatalogSources()
  const missingWallpapers = []
  if (lightBackgroundTypeLocal.value === 'custom' && lightWallpaperLocal.value) {
    if (!await validateSavedWallpaper('light', false)) missingWallpapers.push('light')
  }
  if (darkBackgroundTypeLocal.value === 'custom' && darkWallpaperLocal.value) {
    if (!await validateSavedWallpaper('dark', false)) missingWallpapers.push('dark')
  }
  if (missingWallpapers.length) {
    showToast?.(t('settings.wallpaperNotFound'), 'error')
  }
  
})

//========================= Репорт багов =======================
async function openBugReportEmail() {
  const result = await bugReportForm.value?.validate()
  if (!result?.valid) return

  const subject = t('settings.bugReportMailSubject')
  const body = [
    `${t('settings.bugReportName')}: ${bugReportName.value.trim()}`,
    `${t('settings.bugReportEmail')}: ${bugReportEmail.value.trim()}`,
    '',
    `${t('settings.bugReportDescription')}:`,
    bugReportDescription.value.trim()
  ].join('\n')

  window.location.href = `mailto:${bugReportRecipientEmail}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
}


</script>

<style scoped>

.catalog-color-row {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  padding: 7px 10px;
  border: 1px solid rgba(var(--v-theme-primary), 0.22);
  border-radius: 8px;
  background: rgba(var(--v-theme-primary), 0.055);
}

.catalog-color-name {
  display: flex;
  align-items: center;
  min-width: 0;
  flex: 1;
  gap: 10px;
}

.catalog-color-name span:last-child {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.catalog-color-swatch {
  flex: 0 0 22px;
  width: 22px;
  height: 22px;
  border: 1px solid rgba(var(--v-theme-on-surface), 0.24);
  border-radius: 50%;
  box-shadow: inset 0 0 0 2px rgba(var(--v-theme-surface), 0.82);
}

.catalog-color-picker {
  display: inline-flex;
  overflow: hidden;
  flex: 0 0 34px;
  width: 34px;
  height: 34px;
  border: 1px solid rgba(var(--v-theme-primary), 0.28);
  border-radius: 8px;
  cursor: pointer;
}

.catalog-color-picker input {
  width: 46px;
  height: 46px;
  margin: -6px;
  padding: 0;
  border: 0;
  cursor: pointer;
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.dependency-groups {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 12px;
}

.dependency-group {
  padding: 14px;
  border: 1px solid rgba(var(--v-theme-primary), 0.24);
  border-radius: 8px;
  background: rgba(var(--v-theme-primary), 0.045);
}

.dependency-group-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.dependency-group-title {
  color: rgba(var(--v-theme-on-surface), 0.92);
  font-size: 0.98rem;
  font-weight: 700;
}

.dependency-group-source {
  color: rgba(var(--v-theme-on-surface), 0.55);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.72rem;
  text-align: right;
}

.dependency-list {
  column-width: 190px;
  column-gap: 18px;
}

.dependency-item {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  break-inside: avoid;
  padding: 3px 0;
  color: rgba(var(--v-theme-on-surface), 0.78);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.78rem;
  line-height: 1.35;
}

.dependency-name {
  overflow-wrap: anywhere;
}

.dependency-version {
  flex: 0 0 auto;
  color: rgba(var(--v-theme-on-surface), 0.56);
}

.settings-plugin-mount {
  margin-bottom: 10px;
}

.settings-plugin-mount :deep(.plugin-mount-item) {
  margin-bottom: 8px;
}

.plugin-management {
  padding: 14px;
  border: 1px solid rgba(var(--v-theme-primary), 0.24);
  border-radius: 8px;
  background: rgba(var(--v-theme-primary), 0.045);
}

.plugin-list-header {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(84px, 0.3fr) 44px 76px;
  align-items: baseline;
  column-gap: 12px;
  margin-bottom: 8px;
  color: rgba(var(--v-theme-on-surface), 0.58);
  font-size: 0.72rem;
  font-weight: 600;
}

.plugin-list {
  display: grid;
  grid-template-columns: 1fr;
}

.plugin-list-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(84px, 0.3fr) 44px 76px;
  align-items: center;
  column-gap: 12px;
  break-inside: avoid;
  padding: 1px 0;
  color: rgba(var(--v-theme-on-surface), 0.78);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.78rem;
  line-height: 1.35;
}

.plugin-list-name-cell {
  min-width: 0;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 5px 8px;
}

.plugin-list-name {
  overflow-wrap: anywhere;
}

.plugin-technical-name {
  color: rgba(var(--v-theme-on-surface), 0.5);
  font-size: 0.7rem;
}

.plugin-frontend-issue-badge {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 6px;
  border: 1px solid rgba(var(--v-theme-error), 0.34);
  border-radius: 999px;
  color: rgb(var(--v-theme-error));
  background: rgba(var(--v-theme-error), 0.08);
  font-family: inherit;
  font-size: 0.66rem;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
}

.plugin-restart-badge {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 6px;
  border: 1px solid rgba(var(--v-theme-warning), 0.34);
  border-radius: 999px;
  color: rgb(var(--v-theme-warning));
  background: rgba(var(--v-theme-warning), 0.08);
  font-family: inherit;
  font-size: 0.66rem;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
}

.plugin-list-version {
  color: rgba(var(--v-theme-on-surface), 0.62);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.78rem;
}

.plugin-switch-heading {
  text-align: center;
}

.plugin-settings-heading {
  text-align: center;
}

.plugin-settings-button {
  justify-self: center;
  border-radius: 6px;
}

.plugin-list-row :deep(.v-switch) {
  --v-input-control-height: 36px;
  justify-self: center;
  margin: 0;
}

.plugin-list-row :deep(.v-switch .v-selection-control) {
  --v-selection-control-size: 36px;
  min-height: 36px;
}

@media (max-width: 480px) {
  .plugin-management {
    padding: 10px;
  }

  .plugin-list-header,
  .plugin-list-row {
    grid-template-columns: minmax(0, 1fr) minmax(62px, auto) 40px 60px;
    column-gap: 8px;
  }
}

.source-list {
  display: grid;
  gap: 12px;
}

.source-note {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  color: rgba(var(--v-theme-on-surface), 0.65);
  font-size: 0.78rem;
  line-height: 1.45;
}

.light-pollution-file-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 108px;
  padding: 18px;
  border: 1px solid rgba(var(--v-theme-primary), 0.24);
  border-radius: 8px;
  background: rgba(var(--v-theme-primary), 0.045);
}

.light-pollution-file-copy {
  min-width: 0;
}

.light-pollution-file-title {
  margin-bottom: 8px;
  color: rgba(var(--v-theme-on-surface), 0.92);
  font-size: 1rem;
  font-weight: 700;
}

.light-pollution-file-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  color: rgba(var(--v-theme-on-surface), 0.78);
}

.light-pollution-file-hint {
  max-width: 680px;
  color: rgba(var(--v-theme-on-surface), 0.62);
  font-size: 0.86rem;
  line-height: 1.45;
}

.light-pollution-file-download {
  max-width: 680px;
  margin-top: 8px;
  color: rgba(var(--v-theme-on-surface), 0.7);
  font-size: 0.84rem;
  line-height: 1.45;
}

.light-pollution-file-download a {
  color: rgb(var(--v-theme-primary));
  font-weight: 650;
  text-decoration: none;
}

.light-pollution-file-download a:hover {
  text-decoration: underline;
}

.light-pollution-file-actions {
  display: flex;
  align-items: stretch;
  flex-direction: column;
  gap: 10px;
  flex: 0 0 auto;
  min-width: 210px;
}

.light-pollution-upload-progress {
  display: grid;
  gap: 6px;
}

.light-pollution-upload-percent {
  color: rgba(var(--v-theme-on-surface), 0.7);
  font-size: 0.82rem;
  font-weight: 600;
  text-align: center;
}

@media (max-width: 720px) {
  .light-pollution-file-card {
    align-items: stretch;
    flex-direction: column;
  }
}

.bug-report-field :deep(.v-field--error),
.bug-report-field :deep(.v-messages__message) {
  color: var(--astro-delete) !important;
}

.wallpaper-choice-group :deep(.v-selection-control-group) {
  display: flex;
  flex-flow: row wrap;
  align-items: flex-start;
  gap: 20px;
}

.wallpaper-choice {
  width: 220px;
  max-width: 100%;
}

.wallpaper-preview {
  width: 100%;
  height: 120px;
  border: 1px solid rgba(92, 122, 188, 0.38);
  border-radius: 8px;
  background-position: center;
  background-size: cover;
  box-shadow: 0 14px 30px rgba(65, 83, 123, 0.14);
}

.wallpaper-choice :deep(.v-radio) {
  margin-top: 6px;
}

.wallpaper-preview--light {
  background-image:
    radial-gradient(circle at 16% 0%, rgba(255, 219, 205, 0.72), transparent 34%),
    radial-gradient(circle at 86% 10%, rgba(202, 226, 255, 0.85), transparent 34%),
    linear-gradient(135deg, #f8f6f2 0%, #eef3fa 48%, #f6f7f5 100%);
}

.wallpaper-preview--dark {
  border-color: rgba(145, 166, 218, 0.42);
  background-image:
    radial-gradient(circle at 12% 0%, rgba(72, 89, 132, 0.50), transparent 32%),
    radial-gradient(circle at 90% 5%, rgba(48, 72, 128, 0.42), transparent 34%),
    linear-gradient(135deg, #151a24 0%, #20283a 48%, #131821 100%);
  box-shadow: 0 16px 34px rgba(5, 10, 22, 0.28);
}

.wallpaper-preview--light-custom {
  background-color: rgba(202, 226, 255, 0.48);
}

.wallpaper-preview--dark-custom {
  border-color: rgba(145, 166, 218, 0.42);
  background-color: rgba(48, 72, 128, 0.42);
  box-shadow: 0 16px 34px rgba(5, 10, 22, 0.28);
}

</style>
