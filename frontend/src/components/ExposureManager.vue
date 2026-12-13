<!--ASTROLoger\frontend\src\components\ExposureManager.vue-->

<template>
  <v-dialog v-model="dialog" width="1200" max-width="95vw" persistent>
    <v-card class="session-form-card session-detail-surface-card">
      <v-card-title class="session-form-title">{{ t('session.exposureManagerTitle') }}</v-card-title>
      <v-card-text class="pa-6">
        <!-- Форма добавления новой экспозиции -->
        <v-row class="session-form-fields-row mb-4">
          <v-col cols="2">
            <v-text-field
              v-model.number="newExposure.frame_count"
              :label="t('session.frameCount')"
              type="number"
              step="1"
              min="1"
              max="1000"
              density="compact"
              hide-details="auto"
              :rules="[
                v => (v === null || v === undefined) || (v >= 1 && v <= 1000) || t('session.frameCountRange')
              ]"
            ></v-text-field>
          </v-col>
          <v-col cols="2">
            <v-text-field
              v-model.number="newExposure.exposure"
              :label="t('session.exposureSeconds')"
              type="number"
              step="any"
              min="0"
              max="1500"
              density="compact"
              hide-details="auto"
              :rules="[
                v => (v === null || v === undefined) || (v >= 0 && v <= 1500) || t('session.exposureRange')
              ]"
            ></v-text-field>
          </v-col>
          <v-col cols="2">
            <Select
              v-model="newExposure.filter"
              :items="filterOptions"
              :label="t('session.filter')"
              :menu-props="{ contentClass: 'session-form-select-menu' }"
              density="compact"
              hide-details="auto"
              clearable
            />
          </v-col>
          <v-col cols="2">
            <v-text-field
              v-model.number="newExposure.gain"
              label="Gain (ISO)"
              type="number"
              step="1"
              min="0"
              max="10000"
              density="compact"
              hide-details="auto"
              :rules="[
                v => (v === null || v === undefined) || (v >= 0 && v <= 10000) || t('session.gainRange')
              ]"
            ></v-text-field>
          </v-col>
          <v-col cols="2">
            <v-text-field
              v-model.number="newExposure.temperature"
              :label="t('session.tempShortCelsius')"
              type="number"
              step="0.5"
              min="-50"
              max="60"
              density="compact"
              hide-details="auto"
              :rules="[
                v => (v === null || v === undefined) || (v >= -50 && v <= 60) || t('session.temperatureRange')
              ]"
            ></v-text-field>
          </v-col>
          <v-col cols="2">
            <v-btn color="primary" @click="addExposure" :disabled="!canAdd">{{ t('common.add') }}</v-btn>
          </v-col>
        </v-row>

        <!-- Таблица добавленных экспозиций -->
        <div v-if="exposures.length" class="exposures-table-scroll mb-4 mt-4 dark-table">
          <v-table density="compact" class="dark-table">
            <thead>
              <tr>
                <th>№</th>
                <th>{{ t('session.frameCount') }}</th>
                <th>{{ t('session.exposureSeconds') }}</th>
                <th>{{ t('session.filter') }}</th>
                <th>Gain</th>
                <th>{{ t('session.tempShortCelsius') }}</th>
                <th>{{ t('session.totalSeconds') }}</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(exp, idx) in exposures" :key="idx">
                <td>{{ idx + 1 }}</td>
                <td>{{ exp.frame_count }}</td>
                <td>{{ exp.exposure }}</td>
                <td>{{ exp.filter || '—' }}</td>
                <td>{{ exp.gain ?? '—' }}</td>
                <td>{{ exp.temperature ?? '—' }}</td>
                <td>{{ exp.frame_count * exp.exposure }}</td>
                <td>
                  <v-btn icon variant="text" color="error" @click="removeExposure(idx)">
                    <v-icon>mdi-delete</v-icon>
                  </v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </div>

        <!-- Общая информация и время -->
        <v-divider class="my-4"></v-divider>
        
        <v-row class="session-form-fields-row">
          <v-col cols="12" sm="6">
            <div class="text-subtitle-1">
              <strong>{{ t('session.totalFrameCount') }}:</strong> {{ totalFrameCount }}
            </div>
          </v-col>
          <v-col cols="12" sm="6">
            <div class="text-subtitle-1">
              <strong>{{ t('session.totalExposure') }}:</strong> {{ formatDuration(totalExposureTime) }}
            </div>
          </v-col>
        </v-row>

        <v-row class="session-form-fields-row">
          <v-col cols="12" sm="6">
            <v-text-field
              v-model="localStartTimeLocal"
              :label="t('session.start')"
              type="datetime-local"
              density="compact"
              hide-details
            ></v-text-field>
          </v-col>
          <v-col cols="12" sm="6">
            <v-text-field
              :value="computedEndTimeLocal"
              :label="t('session.end')"
              type="datetime-local"
              density="compact"
              hide-details
              readonly
            ></v-text-field>
          </v-col>
        </v-row>
      </v-card-text>
      <v-card-actions class="session-form-actions">
        <v-spacer></v-spacer>
        <v-btn class="session-form-cancel-btn" @click="close">{{ t('common.cancel') }}</v-btn>
        <v-btn color="primary" @click="save">{{ t('common.save') }}</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useEquipmentStore } from '../stores/equipmentStore'
import Select from './elements/Select.vue'

const equipmentStore = useEquipmentStore()
const { t } = useI18n()

const props = defineProps({
  modelValue: Boolean,
  initialExposures: {
    type: Array,
    default: () => []
  },
  sessionStartTime: {
    type: String,
    default: null
  },
  sessionEndTime: {
    type: String,
    default: null
  }
})

const emit = defineEmits(['update:modelValue', 'save'])

const dialog = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

// Вычисляемое время окончания на основе времени начала и общей выдержки
const computedEndTimeLocal = computed(() => {
  if (!localStartTimeLocal.value) return ''
  const startDate = new Date(localStartTimeLocal.value)
  if (isNaN(startDate.getTime())) return ''
  const totalSecs = totalExposureTime.value
  if (!totalSecs || typeof totalSecs !== 'number' || isNaN(totalSecs) || totalSecs === 0) {
    return ''
  }
  const endDate = new Date(startDate.getTime() + totalSecs * 1000)
  if (isNaN(endDate.getTime())) return ''
  const year = endDate.getFullYear()
  const month = String(endDate.getMonth() + 1).padStart(2, '0')
  const day = String(endDate.getDate()).padStart(2, '0')
  const hours = String(endDate.getHours()).padStart(2, '0')
  const minutes = String(endDate.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day}T${hours}:${minutes}`
})

const exposures = ref([])
const localStartTimeLocal = ref('')

const newExposure = ref({
  frame_count: null,
  exposure: null,
  filter: '',
  gain: null,
  temperature: null
})

const canAdd = computed(() => {
  return newExposure.value.frame_count > 0 && newExposure.value.exposure > 0
})

const totalFrameCount = computed(() => {
  return exposures.value.reduce((sum, exp) => sum + (exp.frame_count || 0), 0)
})

const totalExposureTime = computed(() => {
  return exposures.value.reduce((sum, exp) => sum + (exp.frame_count || 0) * (exp.exposure || 0), 0)
})

const filterOptions = computed(() => {
  const filters = equipmentStore.items
    .filter(item => item.category === 'filter')
    .map(item => item.name)
  return [t('session.noFilter'), ...filters]
})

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

function formatDuration(seconds) {
  if (!seconds) return `0 ${t('session.secondsShort')}`
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = seconds % 60
  const parts = []
  if (hours > 0) parts.push(`${hours} ${t('session.hoursShort')}`)
  if (minutes > 0 || hours > 0) parts.push(`${minutes} ${t('session.minutesShort')}`)
  parts.push(`${secs} ${t('session.secondsShort')}`)
  return parts.join(' ')
}

function addExposure() {
  if (!canAdd.value) return
  let filterValue = newExposure.value.filter
  if (filterValue === t('session.noFilter') || filterValue === '') filterValue = null
  exposures.value.push({
    frame_count: newExposure.value.frame_count,
    exposure: newExposure.value.exposure,
    filter: filterValue,
    gain: newExposure.value.gain ?? null,
    temperature: newExposure.value.temperature ?? null
  })
  newExposure.value = { frame_count: null, exposure: null, filter: '', gain: null, temperature: null }
}

function removeExposure(index) {
  exposures.value.splice(index, 1)
}

function close() {
  dialog.value = false
}

function save() {
  emit('save', {
    exposures: exposures.value,
    start_time: fromLocalDateTime(localStartTimeLocal.value),
    end_time: fromLocalDateTime(computedEndTimeLocal.value)
  })
  close()
}

function loadData() {
  if (props.initialExposures && Array.isArray(props.initialExposures)) {
    exposures.value = JSON.parse(JSON.stringify(props.initialExposures))
  } else {
    exposures.value = []
  }
  localStartTimeLocal.value = toLocalDateTime(props.sessionStartTime || '')
}

watch(() => props.modelValue, (newVal) => {
  if (newVal) loadData()
}, { immediate: true })

watch(() => props.initialExposures, () => {
  if (dialog.value) loadData()
}, { deep: true })

onMounted(() => {
  equipmentStore.fetchEquipment()
})
</script>

<style scoped>
.session-detail-surface-card {
  max-height: calc(100dvh - 48px);
  display: flex;
  flex-direction: column;
}

.session-detail-surface-card :deep(.v-card-text) {
  overflow: hidden;
  flex: 1 1 auto;
}

.exposures-table-scroll {
  max-height: clamp(220px, 42dvh, 460px);
  overflow: hidden;
  border-radius: 4px;
}

.dark-table {
  width: 100%;
  border-collapse: collapse;
  background-color:  rgba(190, 202, 232, 0.0);
}

.dark-table :deep(table) {
  table-layout: fixed;
}

.dark-table :deep(thead),
.dark-table :deep(tbody tr) {
  display: table;
  width: 100%;
  table-layout: fixed;
}

.dark-table :deep(tbody) {
  display: block;
  max-height: clamp(176px, 34dvh, 392px);
  overflow-y: auto;
}

.dark-table :deep(thead th) {
  background-color:  rgba(190, 202, 232, 0.14);
}
</style>
