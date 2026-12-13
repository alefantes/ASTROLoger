<!--ASTROLoger\frontend\src\components\SessionForm.vue-->

<template>
  <v-card class="session-form-card session-detail-surface-card" style="width: 1300px; max-width: 95vw;">
    <v-card-title class="session-form-title">{{ isEdit ? $t('session.edit') : $t('session.new') }}</v-card-title>
    <v-card-text class="pa-6 session-form-content">
      <v-form ref="form" v-model="valid">
        <div class="session-form-layout" style="display: flex; align-items: stretch;">
          <!-- ЛЕВАЯ КОЛОНКА -->
          <div style="flex: 0 0 auto; width: 58.3333%;">
            <div style="border: 0px solid #aaa; border-radius: 12px; padding: 16px;">
              <v-text-field
                v-model="local.title"
                :label="$t('session.title')"
                required
                :rules="[v => !!v || $t('validation.required')]"
                density="compact"
                hide-details="auto"
                class="mb-4"
              ></v-text-field>

              <v-row class="session-form-fields-row">
                <v-col cols="6">
                  <AutocompleteSelect
                    v-model="local.object_name"
                    :items="searchResults"
                    :loading="searchLoading"
                    v-model:search="searchQuery"
                    :label="$t('session.objectName')"
                    :no-data-text="$t('session.startTypingToSearch')"
                    item-title="displayName"
                    item-value="name"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                    clearable
                    :filter="() => true"
                    @update:model-value="onObjectSelected"
                    @blur="onObjectBlur"
                    @keyup.enter="onObjectEnter"
                  />
                </v-col>
                <v-col cols="3">
                  <v-text-field
                    v-model="local.ra"
                    :label="t('session.raHours')"
                    :error-messages="raError"
                    @input="validateRA"
                    append-inner-icon="mdi-crosshairs"
                    :placeholder="$t('session.raPlaceholder')"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
                <v-col cols="3">
                  <v-text-field
                    v-model="local.dec"
                    label="Dec (°)"
                    :error-messages="decError"
                    @input="validateDec"
                    append-inner-icon="mdi-crosshairs"
                    :placeholder="$t('session.decPlaceholder')"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
              </v-row>

              <!-- Географические координаты (без поля "Место") -->
              <v-row class="session-form-fields-row">
                <v-col cols="4">
                  <v-text-field
                    v-model.number="local.latitude"
                    :label="$t('session.latitude')"
                    @paste="onCoordinatesPaste($event, 'latitude')"
                    type="number"
                    step="0.0001"
                    min="-90"
                    max="90"
                    :append-inner-icon="locationIcon"
                    :disabled="isGettingLocation"
                    @click:append-inner="getLocationFromBrowser"
                    :rules="[v => (v===null||v===undefined)||(v>=-90&&v<=90)||$t('validation.latitudeRange')]"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
                <v-col cols="4">
                  <v-text-field
                    v-model.number="local.longitude"
                    :label="$t('session.longitude')"
                    @paste="onCoordinatesPaste($event, 'longitude')"
                    type="number"
                    step="0.0001"
                    min="-180"
                    max="180"
                    :append-inner-icon="locationIcon"
                    :disabled="isGettingLocation"
                    @click:append-inner="getLocationFromBrowser"
                    :rules="[v => (v===null||v===undefined)||(v>=-180&&v<=180)||$t('validation.longitudeRange')]"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
                <v-col cols="4">
                  <v-text-field
                    v-model.number="local.elevation"
                    :label="$t('session.elevation')"
                    type="number"
                    step="1"
                    :rules="[v => (v===null||v===undefined)||v>=-500||$t('validation.elevationMin')]"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
              </v-row>

              <!-- Погода и seeing -->
              <v-row class="session-form-fields-row">
                <v-col cols="3">
                  <v-text-field
                    v-model.number="local.weather_temp"
                    :label="$t('session.temp')"
                    type="number"
                    step="any"
                    :rules="[v => (v===null||v===undefined)||(v>=-50&&v<=60)||$t('validation.tempRange')]"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
                <v-col cols="3">
                  <v-text-field
                    v-model.number="local.weather_humidity"
                    :label="$t('session.humidity')"
                    type="number"
                    :rules="[v => (v===null||v===undefined)||(v>=0&&v<=100)||$t('validation.humidityRange')]"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-text-field>
                </v-col>
                <v-col cols="3">
                  <Select
                    v-model="local.weather_clouds"
                    :items="cloudOptions"
                    item-title="title"
                    item-value="value"
                    :label="$t('session.clouds')"
                    :menu-props="{ contentClass: 'session-form-select-menu' }"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  />
                </v-col>
                <v-col cols="3">
                  <v-select
                    v-model="local.seeing"
                    :items="seeingOptions"
                    item-title="title"
                    item-value="value"
                    :label="$t('session.seeing')"
                    :menu-props="{ contentClass: 'session-form-select-menu' }"
                    density="compact"
                    hide-details="auto"
                    class="mb-4"
                  ></v-select>
                </v-col>
              </v-row>

              <!-- ОПТИЧЕСКАЯ СХЕМА И ДОПОЛНИТЕЛЬНОЕ ОБОРУДОВАНИЕ В ОДНУ СТРОКУ -->
              <v-row class="session-form-fields-row">
                <v-col cols="6">
                  <Select
                    v-model="local.train_id"
                    :items="trainOptions"
                    item-title="name"
                    item-value="id"
                    :label="$t('session.opticalTrain')"
                    clearable
                    :hint="$t('session.opticalTrainHint')"
                    persistent-hint
                    density="compact"
                    class="mb-4"
                  />
                </v-col>
                <v-col cols="6">
                  <Select
                    v-model="local.equipment_ids"
                    :items="equipmentItems"
                    item-title="name"
                    item-value="id"
                    :label="$t('session.additionalEquipment')"
                    multiple
                    chips
                    :hint="$t('session.additionalEquipmentHint')"
                    persistent-hint
                    density="compact"
                    class="mb-4"
                  >
                    <template #chip="{ item, index, props }">
                      <v-chip
                        v-if="index < visibleEquipmentChipCount"
                        v-bind="props"
                        size="small"
                        class="additional-equipment-chip"
                      >
                        {{ item.title }}
                      </v-chip>

                      <v-tooltip
                        v-else-if="index === visibleEquipmentChipCount && hiddenAdditionalEquipmentCount > 0"
                        location="right"
                        :open-delay="10"
                      >
                        <template #activator="{ props: tooltipProps }">
                          <v-chip
                            v-bind="{ ...props, ...tooltipProps }"
                            size="small"
                            class="additional-equipment-chip additional-equipment-more-chip"
                          >
                            {{ t('session.moreEquipment', { count: hiddenAdditionalEquipmentCount }) }}
                          </v-chip>
                        </template>

                        <div>
                          <div class="text-subtitle-2 mb-1">
                            {{ $t('session.additionalEquipment') }}
                          </div>

                          <ul class="pl-3 mb-0">
                            <li v-for="equipment in selectedAdditionalEquipment" :key="equipment.id">
                              {{ equipment.name }}
                            </li>
                          </ul>
                        </div>
                      </v-tooltip>
                    </template>
                  </Select>
                </v-col>
              </v-row>

              <div class="session-actions-grid">
                <div class="session-action-cell">
                  <v-btn
                    color="primary"
                    class="session-action-btn"
                    @click="openExposureManager"
                  >
                    <v-icon left>mdi-timer-sand</v-icon>
                    {{ t('session.addExposures') }}
                  </v-btn>
                </div>

                <div class="session-action-cell">
                  <div class="source-folder-buttons">
                    <v-btn
                      color="primary"
                      prepend-icon="mdi-folder-plus-outline"
                      class="session-action-btn source-folder-add-btn flex-grow-1"
                      :loading="selectingSourceFolder"
                      @click="selectSourceFolder"
                    >
                      {{ $t('session.addSourceFolder') }}
                    </v-btn>
                    <v-btn
                      v-if="local.source_folder_path"
                      color="primary"
                      variant="tonal"
                      class="source-folder-open-btn"
                      :loading="openingSourceFolder"
                      :title="$t('session.openSourceFolder')"
                      :aria-label="$t('session.openSourceFolder')"
                      @click="openSourceFolder"
                    >
                      <v-icon icon="mdi-folder-open-outline" />
                    </v-btn>
                    <div v-else class="source-folder-open-btn-placeholder" aria-hidden="true"></div>
                  </div>
                </div>

                <v-tooltip
                  v-if="local.exposures && local.exposures.length"
                  location="right"
                  :open-delay="10"
                >
                  <template #activator="{ props }">
                    <div v-bind="props" class="exposures-total session-action-info">
                      <v-icon icon="mdi-timer-sand" size="17" />
                      <span>
                        <strong>{{ t('session.totalFrames') }}:</strong> {{ totalExposuresFrameCount }},
                        <strong>{{ t('session.totalExposure') }}:</strong> {{ totalExposuresDuration }} {{ t('session.secondsShort') }}
                      </span>
                    </div>
                  </template>

                  <div>
                    <div class="text-subtitle-2 mb-1">
                      {{ t('session.exposures') }}
                    </div>

                    <ul class="pl-3 mb-0">
                      <li v-for="(exposure, index) in exposureTooltipItems" :key="index">
                        {{ exposure }}
                      </li>
                    </ul>
                  </div>
                </v-tooltip>
                <div v-else class="session-action-info session-action-info--empty" aria-hidden="true"></div>

                <div v-if="local.source_folder_path" class="source-folder-path session-action-info">
                  <v-icon icon="mdi-folder-outline" size="17" />
                  <span>{{ local.source_folder_path }}</span>
                </div>
                <div v-else class="session-action-info session-action-info--empty" aria-hidden="true"></div>

                <!-- Загрузка фото с кнопкой "Загрузить" -->
                <div class="session-upload-row">
                  <v-file-input
                    ref="fileInput"
                    v-model="uploadFiles"
                    :label="$t('session.uploadPhotos')"
                    multiple
                    chips
                    show-size
                    accept="image/*"
                    density="compact"
                    hide-details
                    class="flex-grow-1"
                    @update:model-value="onFilesSelected"
                  ></v-file-input>
                  <v-btn
                    color="primary"
                    class="session-upload-btn"
                    :loading="uploadingPhotos"
                    :disabled="!uploadFiles.length || !sessionIdForUpload"
                    @click="uploadPhotosImmediately"
                  >
                    {{ t('common.upload') }}
                  </v-btn>
                </div>
              </div>

              <!-- Существующие фото -->
              <div v-if="existingPhotos.length > 0" class="mt-4">
                <div class="text-subtitle-2">{{ $t('session.existingPhotos') }}</div>
                <v-slide-group
                  v-if="existingPhotos.length > 6"
                  show-arrows
                  class="uploaded-photos-row uploaded-photos-slider"
                >
                  <v-slide-group-item
                    v-for="photo in existingPhotos"
                    :key="photo.id"
                  >
                    <div class="uploaded-photo-item">
                      <v-img :src="photo.preview_url || '/placeholder.png'" width="80" height="80" cover></v-img>
                      <v-btn
                        icon
                        size="x-small"
                        color="error"
                        class="delete-photo-btn"
                        @click="requestDeleteExistingPhoto(photo.id)"
                        :loading="deletingPhotoId === photo.id"
                      >
                        <v-icon size="small">mdi-close</v-icon>
                      </v-btn>
                    </div>
                  </v-slide-group-item>
                </v-slide-group>
                <v-row v-else class="uploaded-photos-row">
                  <v-col v-for="photo in existingPhotos" :key="photo.id" cols="auto">
                    <div class="uploaded-photo-item">
                      <v-img :src="photo.preview_url || '/placeholder.png'" width="80" height="80" cover></v-img>
                      <v-btn
                        icon
                        size="x-small"
                        color="error"
                        class="delete-photo-btn"
                        @click="requestDeleteExistingPhoto(photo.id)"
                        :loading="deletingPhotoId === photo.id"
                      >
                        <v-icon size="small">mdi-close</v-icon>
                      </v-btn>
                    </div>
                  </v-col>
                </v-row>
                <div v-if="deleteError" class="text-caption text-red mt-2">{{ deleteError }}</div>
              </div>
            </div>
          </div>

          <!-- ПРАВАЯ КОЛОНКА -->
          <div style="flex: 1; display: flex; flex-direction: column; min-width: 0; margin-left: 16px;">
            <div style="border: 0px solid #aaa; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; height: 100%;">
              <v-label class="mb-2">{{ $t('session.notes') }}</v-label>
              <div style="position: relative; flex: 1; min-height: 0;">
                <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0;">
                  <QuillEditor
                    v-model="local.notes"
                    :placeholder="$t('session.notes')"
                    style="height: 100%;"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </v-form>
    </v-card-text>
    <v-card-actions class="session-form-actions">
      <v-btn
        color="primary"
        prepend-icon="mdi-file-chart-outline"
        class="session-guide-logs-btn"
        @click="openGuideLogs"
      >
        {{ t('session.guideLogs') }}
      </v-btn>
      <v-spacer></v-spacer>
      <v-btn class="session-form-cancel-btn" @click="$emit('close')">{{ $t('common.cancel') }}</v-btn>
      <v-btn color="primary" @click="submit" :disabled="!valid">{{ $t('common.save') }}</v-btn>
    </v-card-actions>

    <!-- Диалог управления экспозициями -->
    <ExposureManager
      v-model="exposureDialogVisible"
      :initial-exposures="local.exposures"
      :session-start-time="local.start_time"
      :session-end-time="local.end_time"
      @save="onExposuresSaved"
    />

    <v-dialog v-model="guideLogDialogVisible" max-width="560">
      <v-card class="guide-log-dialog-card">
        <v-card-title class="session-form-title">
          {{ t('session.guideLogs') }}
        </v-card-title>

        <v-card-text>
          <v-file-input
            v-model="guideLogFiles"
            :label="t('session.uploadGuideLogs')"
            multiple
            chips
            show-size
            density="compact"
            accept=".txt,.log"
            prepend-icon="mdi-paperclip"
            hide-details
          />
        </v-card-text>

        <v-card-actions>
          <v-spacer />
          <v-btn
            class="session-form-cancel-btn"
            :disabled="uploadingGuideLogs"
            @click="closeGuideLogDialog"
          >
            {{ t('common.cancel') }}
          </v-btn>
          <v-btn
            color="primary"
            :loading="uploadingGuideLogs"
            :disabled="!guideLogFiles?.length"
            @click="uploadGuideLogs"
          >
            {{ t('common.upload') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDeleteDialog
      v-model="confirmDeletePhoto"
      :title="$t('common.confirmDeletePhoto')"
      :confirm="$t('common.delete')"
      @confirm="confirmDeleteExistingPhoto"
    />
  </v-card>
</template>

<script setup>
import { ref, reactive, watch, computed, onMounted, onUnmounted, inject } from 'vue'
import { useEquipmentStore } from '../stores/equipmentStore'
import { useOpticalTrainStore } from '../stores/opticalTrainStore'
import { useI18n } from 'vue-i18n'
import axios from 'axios'
import QuillEditor from './QuillEditor.vue'
import ExposureManager from './ExposureManager.vue'
import Select from './elements/Select.vue'
import AutocompleteSelect from './elements/AutocompleteSelect.vue'
import ConfirmDeleteDialog from './elements/ConfirmDeleteDialog.vue'

const { t } = useI18n()
const showToast = inject('showToast')
const props = defineProps({ session: Object, isEdit: Boolean })
const emit = defineEmits(['save', 'close', 'photoDeleted'])

const equipmentStore = useEquipmentStore()
const trainStore = useOpticalTrainStore()
const valid = ref(false)
const isGettingLocation = ref(false)
const uploadFiles = ref([])
const existingPhotos = ref([])
const deletingPhotoId = ref(null)
const deleteError = ref('')
const confirmDeletePhoto = ref(false)
const photoToDeleteId = ref(null)
const uploadingPhotos = ref(false)
const selectingSourceFolder = ref(false)
const openingSourceFolder = ref(false)
const guideLogDialogVisible = ref(false)
const guideLogFiles = ref([])
const uploadingGuideLogs = ref(false)

const local = reactive({
  title: '',
  object_name: '',
  catalog_object_id: null,
  ra: '',
  dec: '',
  location_name: '',
  latitude: null,
  longitude: null,
  elevation: null,
  start_time: '',
  end_time: '',
  start_time_local: '',
  end_time_local: '',
  weather_temp: null,
  weather_humidity: null,
  weather_clouds: '',
  seeing: '',
  train_id: null,
  equipment_ids: [],
  notes: '',
  source_folder_path: '',
  exposures: []
})

if (!props.isEdit && !local.title) {
  local.title = t('session.defaultTitle')
}

const raError = ref('')
const decError = ref('')
const equipmentItems = computed(() => equipmentStore.items)
const trainOptions = computed(() => trainStore.items)
const visibleEquipmentChipCount = 3

const selectedAdditionalEquipment = computed(() => {
  const selectedIds = new Set((local.equipment_ids || []).map(id => String(id)))
  return equipmentItems.value.filter(item => selectedIds.has(String(item.id)))
})

const hiddenAdditionalEquipmentCount = computed(() => {
  return Math.max(selectedAdditionalEquipment.value.length - visibleEquipmentChipCount, 0)
})

const totalExposuresFrameCount = computed(() => {
  return local.exposures.reduce((sum, e) => sum + (e.frame_count || 0), 0)
})

const totalExposuresDuration = computed(() => {
  return local.exposures.reduce((sum, e) => sum + (e.frame_count || 0) * (e.exposure || 0), 0)
})

const exposureTooltipItems = computed(() => {
  return (local.exposures || []).map(exp => {
    const filter = exp.filter ? ` (${t('session.filter')}: ${exp.filter})` : ''
    return `${exp.frame_count ?? '-'} x ${exp.exposure ?? '-'} ${t('session.secondsShort')}${filter}`
  })
})

const cloudOptions = [
  { title: t('weather.clear'), value: 'clear' },
  { title: t('weather.cloudy'), value: 'cloudy' },
  { title: t('weather.hazy'), value: 'hazy' }
]
const seeingOptions = [
  { title: t('seeing.poor'), value: 'poor' },
  { title: t('seeing.average'), value: 'average' },
  { title: t('seeing.good'), value: 'good' },
  { title: t('seeing.excellent'), value: 'excellent' }
]

const locationIcon = computed(() => isGettingLocation.value ? 'mdi-loading mdi-spin' : 'mdi-crosshairs-gps')

// ========== ПОИСК ОБЪЕКТОВ В КАТАЛОГЕ ==========
const searchQuery = ref('')
const searchResults = ref([])
const searchLoading = ref(false)
let searchTimeout = null

watch(searchQuery, (newVal) => {
  if (searchTimeout) clearTimeout(searchTimeout)
  if (!newVal || newVal.length < 1) {
    searchResults.value = []
    return
  }
  searchTimeout = setTimeout(async () => {
    searchLoading.value = true
    try {
      const response = await axios.get(`/api/v1/catalog/search?q=${encodeURIComponent(newVal)}&limit=10`)
      const unique = response.data.filter((item, index, self) => 
        index === self.findIndex(i => i.id === item.id)
      )
      searchResults.value = unique.map(item => ({
        ...item,
        displayName: item.common_name ? `${item.name} (${item.common_name})` : item.name
      }))
    } catch (err) {
      console.error('Search error:', err)
      searchResults.value = []
    } finally {
      searchLoading.value = false
    }
  }, 300)
})

function onObjectSelected(selectedName) {
  if (!selectedName || typeof selectedName !== 'string') {
    local.catalog_object_id = null
    return
  }
  const selected = searchResults.value.find(item => item.name === selectedName)
  if (selected) {
    local.catalog_object_id = selected.id
    local.object_name = selected.name
    local.ra = selected.ra || ''
    local.dec = selected.dec || ''
  }
}

function onObjectBlur() {
  if (searchQuery.value && typeof searchQuery.value === 'string') {
    const trimmed = searchQuery.value.trim()
    if (trimmed && local.object_name !== trimmed) {
      local.catalog_object_id = null
      local.object_name = trimmed
    }
  }
  if (!local.object_name && searchQuery.value && typeof searchQuery.value === 'string') {
    local.object_name = searchQuery.value.trim()
  }
}

function onObjectEnter() {
  if (searchQuery.value && typeof searchQuery.value === 'string') {
    const trimmed = searchQuery.value.trim()
    if (trimmed) {
      local.catalog_object_id = null
      local.object_name = trimmed
    }
  }
}
// ===============================================

// ========== ВАЛИДАЦИЯ RA И DEC ==========
function validateRA() {
  raError.value = ''
  const input = local.ra.trim()
  if (!input) {
    local.ra = ''
    return true
  }
  let parts = input.split(/\s+/)
  if (parts.length === 3) {
    let h = parseFloat(parts[0]), m = parseFloat(parts[1]), s = parseFloat(parts[2])
    if (!isNaN(h) && !isNaN(m) && !isNaN(s) && h >= 0 && h <= 24 && m >= 0 && m < 60 && s >= 0 && s < 60) return true
  } else if (parts.length === 2) {
    let h = parseFloat(parts[0]), m = parseFloat(parts[1])
    if (!isNaN(h) && !isNaN(m) && h >= 0 && h <= 24 && m >= 0 && m < 60) return true
  } else if (parts.length === 1) {
    let val = parseFloat(parts[0])
    if (!isNaN(val) && val >= 0 && val <= 24) return true
  }
  let timeMatch = input.match(/^(\d{1,2}):([0-5]?\d)(?::([0-5]?\d))?$/)
  if (timeMatch) {
    let h = parseInt(timeMatch[1]), m = parseInt(timeMatch[2]), s = timeMatch[3] ? parseInt(timeMatch[3]) : 0
    if (h >= 0 && h <= 24 && m >= 0 && m < 60 && s >= 0 && s < 60) return true
  }
  let decimalMatch = input.match(/^(\d+(?:\.\d+)?)\s*h?$/)
  if (decimalMatch) {
    let val = parseFloat(decimalMatch[1])
    if (val >= 0 && val <= 24) return true
  }
  raError.value = t('validation.invalidRA')
  return false
}

function validateDec() {
  decError.value = ''
  const input = local.dec.trim()
  if (!input) {
    local.dec = ''
    return true
  }
  let sign = 1
  let value = input
  if (input.startsWith('+')) sign = 1
  else if (input.startsWith('-')) sign = -1
  if (input.startsWith('+') || input.startsWith('-')) value = input.slice(1)
  let parts = value.split(/\s+/)
  if (parts.length === 3) {
    let d = parseFloat(parts[0]), m = parseFloat(parts[1]), s = parseFloat(parts[2])
    if (!isNaN(d) && !isNaN(m) && !isNaN(s) && d >= 0 && d <= 90 && m >= 0 && m < 60 && s >= 0 && s < 60) return true
  } else if (parts.length === 2) {
    let d = parseFloat(parts[0]), m = parseFloat(parts[1])
    if (!isNaN(d) && !isNaN(m) && d >= 0 && d <= 90 && m >= 0 && m < 60) return true
  } else if (parts.length === 1) {
    let val = parseFloat(parts[0])
    if (!isNaN(val) && val >= 0 && val <= 90) return true
  }
  let timeMatch = value.match(/^(\d{1,2}):([0-5]?\d)(?::([0-5]?\d))?$/)
  if (timeMatch) {
    let d = parseInt(timeMatch[1]), m = parseInt(timeMatch[2]), s = timeMatch[3] ? parseInt(timeMatch[3]) : 0
    if (d >= 0 && d <= 90 && m >= 0 && m < 60 && s >= 0 && s < 60) return true
  }
  let decimalMatch = value.match(/^(\d+(?:\.\d+)?)\s*°?$/)
  if (decimalMatch) {
    let val = parseFloat(decimalMatch[1])
    if (val >= 0 && val <= 90) return true
  }
  decError.value = t('validation.invalidDec')
  return false
}
// ===============================================

// ID сессии для загрузки фото
const sessionIdForUpload = computed(() => {
  if (props.isEdit && props.session?.id) return props.session.id
  if (local.id) return local.id
  return null
})

async function autoSaveSessionIfNeeded() {
  if (props.isEdit || local.id) return local.id
  if (!local.title) local.title = t('session.defaultTitle')
  try {
    const submitData = prepareData()
    const response = await axios.post('/api/v1/sessions/', submitData)
    if (response.data && response.data.id) {
      local.id = response.data.id
      emit('save', response.data, [])
      return response.data.id
    }
  } catch (error) {
    console.error('Auto-save error:', error)
    alert(t('session.autoSaveError'))
    return null
  }
}

function onFilesSelected(files) { console.log('Selected files:', files) }

async function uploadPhotosImmediately() {
  if (!uploadFiles.value.length) return
  uploadingPhotos.value = true
  try {
    let sessionId = sessionIdForUpload.value
    if (!sessionId) {
      sessionId = await autoSaveSessionIfNeeded()
      if (!sessionId) {
        alert(t('session.createForUploadError'))
        return
      }
    }
    for (const file of uploadFiles.value) {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('description', '')
      await axios.post(`/api/v1/upload/session/${sessionId}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    }
    const response = await axios.get(`/api/v1/sessions/${sessionId}`)
    if (response.data && response.data.photos) existingPhotos.value = response.data.photos
    if (!local.id && response.data.id) local.id = response.data.id
    uploadFiles.value = []
  } catch (error) {
    console.error('Upload error:', error)
    alert(t('session.uploadError'))
  } finally {
    uploadingPhotos.value = false
  }
}

async function selectSourceFolder() {
  selectingSourceFolder.value = true
  try {
    const response = await axios.post('/api/v1/system/select-directory')
    if (response.data?.path) local.source_folder_path = response.data.path
  } catch (error) {
    console.error('Folder selection error:', error)
    alert(t('session.sourceFolderSelectError'))
  } finally {
    selectingSourceFolder.value = false
  }
}

async function openSourceFolder() {
  if (!local.source_folder_path) return
  openingSourceFolder.value = true
  try {
    await axios.post('/api/v1/system/open-directory', { path: local.source_folder_path })
  } catch (error) {
    console.error('Open folder error:', error)
    alert(t('session.sourceFolderOpenError'))
  } finally {
    openingSourceFolder.value = false
  }
}



function getLocationFromBrowser() {
  if (!navigator.geolocation) { alert(t('location.errors.notSupported')); return }

  isGettingLocation.value = true
  const options = { enableHighAccuracy: true, timeout: 30000, maximumAge: 0 }

  navigator.geolocation.getCurrentPosition(
    (position) => { local.latitude = Number(position.coords.latitude.toFixed(6)); local.longitude = Number(position.coords.longitude.toFixed(6)); isGettingLocation.value = false},
    (error) => {
      isGettingLocation.value = false
      let errorMessage = t('location.errors.default')
      switch (error.code) {
        case error.PERMISSION_DENIED: errorMessage = t('location.errors.permissionDenied'); break
        case error.POSITION_UNAVAILABLE: errorMessage = t('location.errors.positionUnavailable'); break
        case error.TIMEOUT: errorMessage = t('location.errors.timeout'); break
      }
      alert(errorMessage)
    },
    options
  )
}



function onCoordinatesPaste(event, targetField) {
  const text = event.clipboardData?.getData('text')
  if (!text) return
  const match = text.match(
    /^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/
  )
  if (!match) return
  event.preventDefault()
  const lat = Number(match[1])
  const lon = Number(match[2])
  // Заполняем оба поля
  local.latitude = lat
  local.longitude = lon
}

// ========== РАБОТА С ВРЕМЕНЕМ ==========
function toLocalDateTime(dbString) {
  if (!dbString) return ''
  return dbString.replace(' ', 'T').slice(0, 16)
}

function fromLocalDateTime(localString) {
  if (!localString) return null
  const [date, time] = localString.split('T')
  if (!date || !time) return null
  return `${date} ${time}:00`
}

function updateStartTime(value) {
  local.start_time = fromLocalDateTime(value)
}
function updateEndTime(value) {
  local.end_time = fromLocalDateTime(value)
}
// ===================================================

function onPaste(event) {
  const items = event.clipboardData?.items || []
  const files = []
  for (let i = 0; i < items.length; i++) {
    if (items[i].type.indexOf('image') !== -1) {
      const file = items[i].getAsFile()
      if (file) files.push(file)
    }
  }
  if (files.length > 0) {
    uploadFiles.value = files
    event.preventDefault()
  }
}

function requestDeleteExistingPhoto(photoId) {
  deleteError.value = ''
  photoToDeleteId.value = photoId
  confirmDeletePhoto.value = true
}

async function confirmDeleteExistingPhoto() {
  if (!photoToDeleteId.value) return
  const photoId = photoToDeleteId.value
  confirmDeletePhoto.value = false
  deletingPhotoId.value = photoId
  try {
    await axios.delete(`/api/v1/photos/${photoId}`)
    existingPhotos.value = existingPhotos.value.filter(p => p.id !== photoId)
    emit('photoDeleted', photoId)
    showToast?.(t('session.photoDeleted'), 'success')
  } catch (error) {
    console.error(error)
    deleteError.value = t('errors.deletePhotoFailed')
    showToast?.(t('errors.deletePhotoFailed'), 'error')
  } finally {
    deletingPhotoId.value = null
    photoToDeleteId.value = null
  }
}

function prepareData() {
  const data = { ...local }
  const stringFields = ['object_name', 'ra', 'dec', 'location_name', 'weather_clouds', 'seeing', 'notes', 'source_folder_path']
  stringFields.forEach(field => {
    if (data[field] === '') data[field] = null
  })
  const numberFields = ['latitude', 'longitude', 'elevation', 'weather_temp', 'weather_humidity']
  numberFields.forEach(field => {
    if (data[field] === '' || data[field] === null || data[field] === undefined || isNaN(data[field]))
      data[field] = null
  })
  if (data.start_time === '') data.start_time = null
  if (data.end_time === '') data.end_time = null
  if (data.train_id === 0) data.train_id = null
  delete data.start_time_local
  delete data.end_time_local
  delete data.id
  return data
}

function submit() {
  if (!validateRA() || !validateDec()) return
  if (!local.title) return
  const submitData = prepareData()
  emit('save', submitData, uploadFiles.value)
}

// ========== УПРАВЛЕНИЕ ЭКСПОЗИЦИЯМИ ==========
const exposureDialogVisible = ref(false)

function openExposureManager() {
  exposureDialogVisible.value = true
}

function onExposuresSaved(data) {
  local.exposures = data.exposures
  if (data.start_time) {
    local.start_time = data.start_time
    local.start_time_local = toLocalDateTime(data.start_time)
  }
  if (data.end_time) {
    local.end_time = data.end_time
    local.end_time_local = toLocalDateTime(data.end_time)
  }
}
// ==========================================

function openGuideLogs() {
  guideLogDialogVisible.value = true
}

function closeGuideLogDialog() {
  if (uploadingGuideLogs.value) return
  guideLogDialogVisible.value = false
}

async function uploadGuideLogs() {
  if (!guideLogFiles.value?.length) return
  uploadingGuideLogs.value = true
  try {
    let sessionId = sessionIdForUpload.value
    if (!sessionId) {
      sessionId = await autoSaveSessionIfNeeded()
      if (!sessionId) {
        alert(t('session.createForGuideLogUploadError'))
        return
      }
    }

    for (const file of guideLogFiles.value) {
      const formData = new FormData()
      formData.append('file', file)
      await axios.post(`/api/v1/guide-logs/session/${sessionId}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    }

    guideLogFiles.value = []
    guideLogDialogVisible.value = false
    showToast?.(t('session.guideLogsUploaded'), 'success')
  } catch (error) {
    console.error('Guide log upload error:', error)
    alert(t('session.guideLogUploadError'))
  } finally {
    uploadingGuideLogs.value = false
  }
}

watch(() => props.session, (newVal) => {
  if (newVal) {
    Object.assign(local, newVal)
    local.start_time_local = toLocalDateTime(newVal.start_time || '')
    local.end_time_local = toLocalDateTime(newVal.end_time || '')
    local.equipment_ids = newVal.equipment?.map(e => e.id) || []
    local.train_id = newVal.train?.id || null
    if (newVal.photos) existingPhotos.value = newVal.photos
    if (local.ra === null) local.ra = ''
    if (local.dec === null) local.dec = ''
    if (local.object_name === null) local.object_name = ''
    if (local.catalog_object_id === undefined) local.catalog_object_id = null
    if (local.location_name === null) local.location_name = ''
    if (local.weather_clouds === null) local.weather_clouds = ''
    if (local.seeing === null) local.seeing = ''
    if (local.notes === null) local.notes = ''
    if (local.source_folder_path === null) local.source_folder_path = ''
    if (newVal.exposures) local.exposures = newVal.exposures
  }
}, { immediate: true })

onMounted(() => { 
  trainStore.fetchTrains()
  document.addEventListener('paste', onPaste)
})

onUnmounted(() => {
  document.removeEventListener('paste', onPaste)
})
</script>

<style scoped>
.delete-photo-btn {
  position: absolute;
  top: 0;
  right: 0;
}
.uploaded-photos-row {
  margin-top: 4px;
}
.uploaded-photos-slider {
  max-width: 100%;
}
.uploaded-photos-slider :deep(.v-slide-group__container) {
  overflow: hidden;
}
.uploaded-photos-slider :deep(.v-slide-group__content) {
  gap: 12px;
  padding: 0 4px;
}
.uploaded-photos-slider :deep(.v-slide-group__prev),
.uploaded-photos-slider :deep(.v-slide-group__next) {
  min-width: 40px;
  flex: 0 0 40px;
}
.uploaded-photo-item {
  position: relative;
  padding-top: 12px;
  padding-right: 12px;
  width: 92px;
  min-height: 92px;
}
.session-action-btn {
  height: 40px !important;
  min-height: 40px !important;
}
.session-actions-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 8px;
  row-gap: 12px;
  align-items: start;
  margin-top: -12px;
  margin-bottom: 16px;
}
.session-action-cell {
  min-width: 0;
  height: 40px;
  display: flex;
  align-items: stretch;
}
.source-folder-buttons {
  display: flex;
  align-items: stretch;
  gap: 8px;
  width: 100%;
  min-width: 0;
}
.source-folder-add-btn {
  flex: 1 1 0 !important;
  width: 0;
  min-width: 0;
  padding-inline: 10px;
  font-size: 0.75rem;
  letter-spacing: 0.025em;
  white-space: nowrap;
}
.source-folder-open-btn {
  flex: 0 0 80px;
  width: 80px;
  min-width: 80px;
  height: 40px !important;
  min-height: 40px !important;
  border-radius: 8px;
}
.source-folder-open-btn-placeholder {
  flex: 0 0 80px;
  width: 80px;
  min-width: 80px;
  height: 40px;
  visibility: hidden;
}
.session-action-info {
  min-height: 40px;
  align-self: stretch;
}
.session-action-info--empty {
  visibility: hidden;
}
.session-upload-row {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.session-upload-btn {
  height: 40px !important;
  min-height: 40px !important;
}
.session-guide-logs-btn {
  height: 40px !important;
  min-height: 40px !important;
}
.guide-log-dialog-card {
  overflow: hidden;
}
.additional-equipment-chip {
  max-width: 132px;
  margin-inline-end: 4px;
}
.additional-equipment-chip :deep(.v-chip__content) {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.additional-equipment-more-chip {
  cursor: help;
}
.source-folder-path,
.exposures-total {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
  padding: 9px 11px;
  border: 1px solid rgba(var(--v-theme-primary), 0.22);
  border-radius: 9px;
  color: rgba(var(--v-theme-on-surface), 0.72);
  background: rgba(var(--v-theme-primary), 0.055);
  font-size: 0.78rem;
}
.exposures-total {
  line-height: 1.35;
  cursor: help;
}
.source-folder-path span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.exposures-total span {
  min-width: 0;
}
:deep(.quill-editor-wrapper) {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
}
:deep(.ql-toolbar) {
  flex: 0 0 auto;
}
:deep(.ql-container) {
  flex: 1 1 auto;
  min-height: 0 !important;
  height: auto !important;
  overflow: hidden;
}
:deep(.ql-editor) {
  min-height: 0 !important;
  height: 100%;
  overflow-y: auto;
  padding-bottom: 24px;
}
</style>
