<template>
  <div class="nina-connector-action">
    <DialogWindow
      v-if="isSettingsMount"
      :model-value="settingsDialogOpen"
      :title="settingsDialogTitle"
      :width="680"
      @update:model-value="updateSettingsDialog"
    >
      <div class="nina-settings">
        <v-text-field
          v-model="settingsAddress"
          :label="nt('settingsAddressLabel')"
          :hint="nt('settingsAddressHint')"
          :placeholder="DEFAULT_CONNECTOR_ADDRESS"
          type="url"
          density="compact"
          persistent-hint
          :disabled="settingsLoading || settingsSaving"
          @keyup.enter="savePluginSettings()"
        />
      </div>

      <template #actions>
        <v-btn
          color="primary"
          variant="text"
          :disabled="settingsLoading || settingsSaving"
          @click="resetPluginSettings"
        >
          {{ nt('settingsReset') }}
        </v-btn>
        <v-btn
          color="primary"
          variant="flat"
          :loading="settingsSaving"
          :disabled="settingsLoading"
          @click="savePluginSettings()"
        >
          {{ nt('settingsSave') }}
        </v-btn>
      </template>
    </DialogWindow>
    <template v-else-if="isEquipmentMount || isOpticalTrainMount">
      <v-btn v-if="isEquipmentMount" color="primary" :loading="equipmentLoading" @click="openEquipmentDialog(false)">
        {{ nt('equipmentAddButton') }}
      </v-btn>
      <v-btn v-else color="primary" :loading="equipmentLoading" @click="openOpticalTrainImport">
        {{ nt('opticalTrainAddFromNina') }}
      </v-btn>

      <DialogWindow
        v-model="equipmentDialog"
        :title="nt(isSetupImportMode ? 'opticalTrainDialogTitle' : 'equipmentDialogTitle')"
        :width="820"
        scrollable
      >
          <div class="nina-connector-action__equipment-fields">
            <v-text-field
              v-if="isSetupImportMode"
              v-model="opticalTrainName"
              :label="nt('opticalTrainNameLabel')"
              :disabled="equipmentLoading || equipmentImporting"
              class="mb-3"
            />
            <Select
              v-if="selectedEquipmentKeys.length && !isSetupImportMode"
              v-model="equipmentCategory"
              :items="equipmentCategories"
              item-title="title"
              item-value="value"
              :label="nt('equipmentCategoryMapping')"
              :disabled="equipmentLoading || equipmentImporting"
              class="mb-3"
              @update:model-value="setEquipmentCategory"
            />
          </div>
          <div>
            <v-alert v-if="equipmentError" type="error" variant="tonal" class="mb-3">
              {{ equipmentError }}
            </v-alert>
            <v-alert v-if="equipmentLoaded && !equipmentSections.length" type="info" variant="tonal" class="mb-3">
              {{ nt('noEquipment') }}
            </v-alert>

            <div v-if="equipmentSections.length" class="nina-connector-action__equipment-list">
              <v-card v-for="section in equipmentSections" :key="section.key"
                variant="outlined" :class="['mb-3 nina-connector-action__equipment-section', equipmentSectionThemeClass]">
                <v-card-title class="d-flex align-center ga-2">
                  <span>{{ nt(section.titleKey) }}</span>
                  <v-chip size="small" variant="tonal">{{ section.devices.length }}</v-chip>
                  <v-spacer />
                </v-card-title>
                <v-card-text>
                  <div v-if="!section.devices.length" class="text-body-2 text-medium-emphasis">
                    {{ nt(section.deviceCount ? 'allDriversImported' : 'noDriversInGroup') }}
                  </div>
                  <div v-for="(device, index) in section.devices" :key="device.id || `${section.key}-${index}`"
                    class="nina-connector-action__equipment-entry">
                    <div class="d-flex align-center ga-3">
                      <div class="flex-grow-1">
                        <div
                          class="nina-connector-action__equipment-checkbox-hitarea"
                        >
                          <v-checkbox
                            :model-value="isEquipmentDeviceSelected(section.key, device, index)"
                            :label="device.name || device.id || nt('unnamedDriver')"
                            color="primary"
                            hide-details
                            density="compact"
                            :disabled="equipmentLoading || equipmentImporting || (isSetupImportMode && !device.astrologer_imported)"
                            @update:model-value="setEquipmentDeviceSelected(section, device, index, $event)"
                          />
                          <button
                            v-if="isSetupImportMode && !device.astrologer_imported && !equipmentLoading && !equipmentImporting"
                            type="button"
                            class="nina-connector-action__equipment-checkbox-blocker"
                            :aria-label="nt('opticalTrainEquipmentNotImported')"
                            @click.stop="notifySetupEquipmentNotImported(device)"
                          />
                        </div>
                        <div v-if="isSetupImportMode && !device.astrologer_imported" class="text-caption text-warning ml-9">
                          {{ nt('opticalTrainEquipmentNotImported') }}
                        </div>
                        <div class="text-body-2 text-medium-emphasis ml-9">
                          {{ nt('equipmentDisplayName') }}: {{ device.display_name || '—' }}
                          · {{ nt('equipmentDriverCategory') }}: {{ device.category || '—' }}
                        </div>
                        <div class="text-caption text-medium-emphasis ml-9">ID: {{ device.id || '—' }}</div>
                      </div>
                      <div class="d-flex flex-wrap ga-1">
                        <v-chip v-if="device.is_connected" size="x-small" color="success" variant="tonal">
                          {{ nt('driverConnectedInNina') }}
                        </v-chip>
                      </div>
                    </div>
                  </div>

                  <div v-if="section.filters.length" class="mt-3">
                    <div class="text-subtitle-2 mb-1">{{ nt('equipmentFilters') }}</div>
                    <div v-for="(filter, index) in section.filters" :key="`${filter.name || 'filter'}-${index}`"
                      class="text-body-2 nina-connector-action__equipment-filter">
                      {{ filter.name || '—' }} · {{ nt('equipmentPosition') }}: {{ filter.position ?? '—' }}
                    </div>
                  </div>
                </v-card-text>
              </v-card>
            </div>
          </div>
          <template #actions>
            <v-btn :class="['nina-connector-action__cancel', cancelThemeClass]" variant="outlined" :disabled="equipmentLoading || equipmentImporting" @click="closeEquipmentDialog">{{ nt('cancel') }}</v-btn>
            <v-btn color="primary" variant="tonal" :loading="equipmentLoading" :disabled="equipmentImporting" @click="refreshEquipment">
              {{ nt('refreshEquipment') }}
            </v-btn>
            <v-btn
              color="primary"
              variant="flat"
              :loading="equipmentImporting"
              :disabled="!selectedEquipmentKeys.length || equipmentLoading || (isSetupImportMode ? !opticalTrainName.trim() : !equipmentCategory)"
              @click="isSetupImportMode ? createOpticalTrainFromSelection() : importSelectedEquipment()"
            >
              {{ nt(isSetupImportMode ? 'createSelectedOpticalTrain' : 'createSelectedEquipment', { count: selectedEquipmentKeys.length }) }}
            </v-btn>
          </template>
      </DialogWindow>
    </template>

    <template v-else>
      <v-btn color="primary" variant="flat" @click="openDialog">{{ nt('addButton') }}</v-btn>

      <DialogWindow v-model="dialog" :title="nt('dialogTitle')" :width="760" scrollable>
        <v-alert v-if="error" type="error" variant="tonal" class="mb-3">{{ error }}</v-alert>
        <v-alert v-if="loaded && !hasSession" type="info" variant="tonal" class="mb-3">
          {{ nt('noSequence') }}
        </v-alert>
        <v-alert v-if="loaded && hasSession && !entries.length" type="info" variant="tonal" class="mb-3">
          {{ nt('noObjects') }}
        </v-alert>
        <v-alert v-if="selectedIndices.some(index => !entries[index]?.is_running)"
          type="warning" variant="tonal" class="mb-3">
          {{ nt('notRunningNotice') }}
        </v-alert>
        <v-alert v-if="selectedIndices.some(index => entries[index]?.has_unmapped_exposures)"
          type="warning" variant="tonal" class="mb-3">
          {{ nt('unknownExposuresNotice') }}
        </v-alert>

        <div>
          <div v-if="entries.length" class="text-body-2 text-medium-emphasis mb-2">
            {{ nt('chooseObjects') }}
          </div>
          <div v-for="(entry, index) in entries" :key="index" class="nina-connector-action__entry">
            <v-checkbox
              v-model="selectedIndices"
              :value="index"
              :label="entry.session.title"
              color="primary"
              hide-details
              density="compact"
              :disabled="loading"
            />
            <div class="text-body-2 text-medium-emphasis ml-9">
              {{ nt(entry.sequence_type === 'simple' ? 'simple' : 'advanced') }}
              · {{ nt(entry.is_running ? 'running' : 'prepared') }}
              · {{ nt('frames') }}: {{ entry.planned_frames ?? '—' }}
            </div>
            <div class="text-body-2 text-medium-emphasis ml-9">
              {{ nt('coordinates') }}: {{ entry.session.ra ?? '—' }} / {{ entry.session.dec ?? '—' }}
              · {{ nt('exposures') }}: {{ entry.session.exposures.length }}
            </div>
          </div>
        </div>
        <template #actions>
          <v-btn :class="['nina-connector-action__cancel', cancelThemeClass]" variant="outlined" :disabled="loading" @click="close">{{ nt('cancel') }}</v-btn>
          <v-btn color="primary" variant="tonal" :loading="loading" @click="loadSessions">
            {{ nt('refresh') }}
          </v-btn>
          <v-btn v-if="entries.length" color="primary" variant="flat"
            :disabled="loading || !selectedIndices.length"
            :loading="loading" @click="createSessions">
            {{ nt('createSelected', { count: selectedIndices.length }) }}
          </v-btn>
        </template>
      </DialogWindow>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useTheme } from 'vuetify'
import DialogWindow from '@/components/elements/DialogWindow.vue'
import Select from '@/components/elements/Select.vue'
import en from '../locales/en.json'
import ru from '../locales/ru.json'

const props = defineProps({
  context: { type: Object, default: () => ({}) },
  plugin: { type: Object, default: () => ({}) }
})

const { locale } = useI18n()
const theme = useTheme()
const cancelThemeClass = computed(() => (
  theme.global.current.value.dark
    ? 'nina-connector-action__cancel--dark'
    : 'nina-connector-action__cancel--light'
))
const equipmentSectionThemeClass = computed(() => (
  theme.global.current.value.dark
    ? 'nina-connector-action__equipment-section--dark'
    : 'nina-connector-action__equipment-section--light'
))
const DEFAULT_CONNECTOR_ADDRESS = 'http://127.0.0.1:1889'
const settingsDialogOpen = ref(true)
const isSettingsMount = computed(() => (
  props.plugin?.zone === 'plugin_settings' || props.plugin?.mount?.zone === 'plugin_settings'
))
const settingsDialogTitle = computed(() => nt('settingsTitle', {
  plugin: props.plugin?.displayName || props.plugin?.display_name || props.plugin?.name || 'NINA Connector'
}))
const isEquipmentMount = computed(() => (
  props.plugin?.mount?.id === 'nina-equipment-action' ||
  props.plugin?.zone === 'equipment_list_actions'
))
const isOpticalTrainMount = computed(() => (
  props.plugin?.mount?.id === 'nina-optical-train-action' ||
  props.plugin?.zone === 'optical_train_list_actions'
))
const messages = computed(() => String(locale.value || 'en').startsWith('ru') ? ru : en)
function nt(key, params = {}) {
  const template = String(messages.value[key] ?? en[key] ?? key)
  return Object.entries(params).reduce(
    (text, [name, value]) => text.replaceAll(`{${name}}`, String(value ?? '')),
    template
  )
}

function notifyPluginSettings(message, kind) {
  props.context.notify?.(message, kind)
}

function updateSettingsDialog(isOpen) {
  settingsDialogOpen.value = isOpen
  if (!isOpen) props.context.closeSettings?.()
}

async function loadPluginSettings() {
  const response = await fetch('/api/v1/plugins/nina/config')
  const payload = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(payload.detail || nt('settingsLoadFailed'))
  settingsAddress.value = normalizeConnectorAddress(payload.address) || DEFAULT_CONNECTOR_ADDRESS
}

async function refreshPluginSettings() {
  settingsLoading.value = true
  try {
    await loadPluginSettings()
  } catch (cause) {
    notifyPluginSettings(`${nt('settingsLoadFailed')} ${cause?.message || ''}`.trim(), 'error')
  } finally {
    settingsLoading.value = false
  }
}

async function savePluginSettings(isReset = false) {
  const address = isReset
    ? DEFAULT_CONNECTOR_ADDRESS
    : (normalizeConnectorAddress(settingsAddress.value) || DEFAULT_CONNECTOR_ADDRESS)
  settingsSaving.value = true
  try {
    const response = isReset
      ? await fetch('/api/v1/plugins/nina/settings', { method: 'DELETE' })
      : await fetch('/api/v1/plugins/nina/config', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ address })
        })
    const payload = await response.json().catch(() => ({}))
    if (!response.ok) throw new Error(payload.detail || nt('settingsSaveFailed'))
    settingsAddress.value = isReset
      ? DEFAULT_CONNECTOR_ADDRESS
      : (normalizeConnectorAddress(payload.address) || DEFAULT_CONNECTOR_ADDRESS)
    notifyPluginSettings(nt(isReset ? 'settingsResetDone' : 'settingsSaved'), 'success')
  } catch (cause) {
    notifyPluginSettings(`${nt('settingsSaveFailed')} ${cause?.message || ''}`.trim(), 'error')
  } finally {
    settingsSaving.value = false
  }
}

function resetPluginSettings() {
  return savePluginSettings(true)
}

function normalizeConnectorAddress(value) {
  return String(value || '')
    .trim()
    .replace(/\/+$/, '')
    .replace(/\/api\/v1\/(?:session\/current|equipment\/current|equipment)$/, '')
}

async function loadConnectorAddress() {
  const response = await fetch('/api/v1/plugins/nina/config')
  const payload = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(payload.detail || nt('fetchFailed'))
  connectorAddress.value = normalizeConnectorAddress(payload.address)
  if (!connectorAddress.value) throw new Error(nt('fetchFailed'))
}

function connectorHostPort() {
  try {
    return new URL(connectorAddress.value).host
  } catch {
    return connectorAddress.value
  }
}

function openOpticalTrainImport() {
  openEquipmentDialog(true)
}

const dialog = ref(false)
const equipmentDialog = ref(false)
const loading = ref(false)
const loaded = ref(false)
const error = ref('')
const hasSession = ref(false)
const entries = ref([])
const selectedIndices = ref([])
const connectorAddress = ref('')
const settingsAddress = ref(DEFAULT_CONNECTOR_ADDRESS)
const settingsLoading = ref(false)
const settingsSaving = ref(false)
const equipmentLoading = ref(false)
const equipmentLoaded = ref(false)
const equipmentError = ref('')
const equipmentPayload = ref(null)
const equipmentImporting = ref(false)
const isSetupImportMode = ref(false)
const opticalTrainName = ref('')
const selectedEquipmentKeys = ref([])
const selectedEquipmentGroup = ref(null)
const equipmentCategory = ref('')

const equipmentCategories = computed(() => [
  { title: nt('categoryTelescope'), value: 'telescope' },
  { title: nt('categoryCamera'), value: 'camera' },
  { title: nt('categoryMount'), value: 'mount' },
  { title: nt('categoryFilter'), value: 'filter' },
  { title: nt('categoryAccessory'), value: 'accessory' },
  { title: nt('categoryGuide'), value: 'guide' },
  { title: nt('categoryPc'), value: 'pc' },
  { title: nt('categoryFilterWheel'), value: 'filter_wheel' },
  { title: nt('categoryFocuser'), value: 'focuser' },
  { title: nt('categoryRotator'), value: 'rotator' },
  { title: nt('categoryFlat'), value: 'flat' },
  { title: nt('categoryCorrector'), value: 'corrector' }
])

const equipmentSections = computed(() => Object.entries(equipmentPayload.value || {})
  .filter(([, group]) => group && typeof group === 'object' && !Array.isArray(group))
  .map(([key, group]) => ({
    key,
    titleKey: ({
      camera: 'equipmentTypeCamera', mount: 'equipmentTypeMount', focuser: 'equipmentTypeFocuser',
      filter_wheel: 'equipmentTypeFilterWheel', rotator: 'equipmentTypeRotator', guider: 'equipmentTypeGuider',
      dome: 'equipmentTypeDome', flat_device: 'equipmentTypeFlatDevice', weather: 'equipmentTypeWeather',
      switch: 'equipmentTypeSwitch', safety_monitor: 'equipmentTypeSafetyMonitor'
    })[key] || key,
    deviceCount: Array.isArray(group.devices) ? group.devices.length : 0,
    devices: Array.isArray(group.devices)
      ? group.devices.filter(device => isSetupImportMode.value || !device?.astrologer_imported)
      : [],
    filters: Array.isArray(group.filters) ? group.filters : []
  }))
)

async function openEquipmentDialog(forSetup = false) {
  isSetupImportMode.value = forSetup
  equipmentDialog.value = true
  equipmentLoading.value = true
  equipmentLoaded.value = false
  equipmentError.value = ''
  equipmentPayload.value = null
  selectedEquipmentKeys.value = []
  selectedEquipmentGroup.value = null
  equipmentCategory.value = ''
  opticalTrainName.value = forSetup ? nt('defaultOpticalTrainName') : ''
  try {
    await refreshEquipment()
  } catch (cause) {
    equipmentError.value = cause?.message || nt('fetchFailed')
  } finally {
    equipmentLoading.value = false
  }
}

async function refreshEquipment() {
  equipmentLoading.value = true
  equipmentLoaded.value = false
  equipmentError.value = ''
  equipmentPayload.value = null
  selectedEquipmentKeys.value = []
  selectedEquipmentGroup.value = null
  equipmentCategory.value = ''
  try {
    await loadConnectorAddress()
    const route = isSetupImportMode.value ? 'equipment/current' : 'equipment'
    const response = await fetch(`/api/v1/plugins/nina/${route}`)
    const payload = await response.json().catch(() => ({}))
    if (!response.ok) {
      if (payload.detail === 'nina_connector_unreachable') throw new Error(nt('unreachable', { address: connectorHostPort() }))
      if (payload.detail === 'nina_connector_not_ready') throw new Error(nt('equipmentNotReady'))
      if (payload.detail === 'nina_connector_invalid_equipment_address') throw new Error(nt('invalidEquipmentAddress'))
      if (payload.detail === 'nina_connector_invalid_payload') throw new Error(nt('invalidData'))
      throw new Error(nt('fetchFailed'))
    }
    if (!payload || typeof payload !== 'object' || !payload.camera || !Array.isArray(payload.camera.devices)) {
      throw new Error(nt('invalidData'))
    }
    equipmentPayload.value = payload
    equipmentLoaded.value = true
  } catch (cause) {
    equipmentError.value = cause?.message || nt('fetchFailed')
  } finally {
    equipmentLoading.value = false
  }
}

function equipmentDeviceKey(section, device, index) {
  return `${section.key}:${device.id || device.name || index}`
}

function isEquipmentDeviceSelected(sectionKey, device, index) {
  return selectedEquipmentKeys.value.includes(`${sectionKey}:${device.id || device.name || index}`)
}

function defaultEquipmentCategory(groupKey) {
  return ({
    camera: 'camera', mount: 'mount', focuser: 'focuser', filter_wheel: 'filter_wheel',
    rotator: 'rotator', guider: 'guide', flat_device: 'flat',
    dome: 'accessory', weather: 'accessory', switch: 'accessory', safety_monitor: 'accessory'
  })[groupKey] || 'accessory'
}

function equipmentCategoryTitle(category) {
  return equipmentCategories.value.find(item => item.value === category)?.title || category || '—'
}

function setEquipmentCategory(value) {
  equipmentCategory.value = value
  const expectedCategory = defaultEquipmentCategory(selectedEquipmentGroup.value)
  if (value && value !== expectedCategory) {
    const section = equipmentSections.value.find(item => item.key === selectedEquipmentGroup.value)
    props.context.notify?.(nt('equipmentCategoryOverride', {
      source: section ? nt(section.titleKey) : selectedEquipmentGroup.value,
      target: equipmentCategoryTitle(value)
    }), 'warning')
  }
}

function setEquipmentDeviceSelected(section, device, index, isSelected) {
  const key = equipmentDeviceKey(section, device, index)
  if (isSelected && device.astrologer_imported && !isSetupImportMode.value) {
    props.context.notify?.(nt('equipmentAlreadyImported', {
      category: equipmentCategoryTitle(device.astrologer_imported.category)
    }), 'warning')
    return
  }
  if (isSelected) {
    if (!isSetupImportMode.value && selectedEquipmentGroup.value && selectedEquipmentGroup.value !== section.key) {
      props.context.notify?.(nt('equipmentOneGroupOnly'), 'warning')
      return
    }
    selectedEquipmentGroup.value = section.key
    selectedEquipmentKeys.value = [...new Set([...selectedEquipmentKeys.value, key])]
    if (!isSetupImportMode.value && !equipmentCategory.value) equipmentCategory.value = defaultEquipmentCategory(section.key)
    return
  }

  selectedEquipmentKeys.value = selectedEquipmentKeys.value.filter(value => value !== key)
  if (!selectedEquipmentKeys.value.length) {
    selectedEquipmentGroup.value = null
    equipmentCategory.value = ''
  }
}

function notifySetupEquipmentNotImported(device) {
  if (isSetupImportMode.value && !device?.astrologer_imported && !equipmentLoading.value && !equipmentImporting.value) {
    props.context.notify?.(nt('opticalTrainEquipmentNotImported'), 'warning')
  }
}

async function importSelectedEquipment() {
  if (props.context?.apiVersion !== 1) {
    props.context.notify?.(nt('equipmentApiUnavailable'), 'error')
    return
  }
  const section = equipmentSections.value.find(item => item.key === selectedEquipmentGroup.value)
  if (!section || !equipmentCategory.value) return
  const selected = section.devices
    .map((device, index) => ({ device, index, key: equipmentDeviceKey(section, device, index) }))
    .filter(item => selectedEquipmentKeys.value.includes(item.key))
  if (!selected.length) return

  equipmentImporting.value = true
  equipmentError.value = ''
  let created = 0
  const failures = []
  const alreadyImported = []
  try {
    for (const { device, key } of selected) {
      try {
        if (typeof device.name !== 'string' || !device.name.trim()) {
          throw new Error(nt('invalidEquipmentName'))
        }
        if (typeof device.id !== 'string' || !device.id.trim()) {
          throw new Error(nt('invalidEquipmentName'))
        }
        const response = await fetch('/api/v1/plugins/nina/equipment/import', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            group: section.key,
            device_id: device.id,
            name: device.name.trim(),
            display_name: device.display_name,
            category: equipmentCategory.value
          })
        })
        const result = await response.json().catch(() => ({}))
        if (!response.ok) {
          const detail = result.detail
          if (detail?.code === 'nina_equipment_already_imported') {
            alreadyImported.push(nt('equipmentAlreadyImported', {
              category: equipmentCategoryTitle(detail.category)
            }))
            selectedEquipmentKeys.value = selectedEquipmentKeys.value.filter(value => value !== key)
            continue
          }
          throw new Error(equipmentCreationError(detail))
        }
        device.astrologer_imported = { equipment_id: result.id, name: result.name, category: result.category }
        created += 1
        selectedEquipmentKeys.value = selectedEquipmentKeys.value.filter(value => value !== key)
      } catch (cause) {
        failures.push(`${device.name || device.id || nt('unnamedDriver')}: ${cause?.message || equipmentCreationError(cause)}`)
      }
    }
    if (created) await props.context.host?.equipment?.refresh?.()
    if (alreadyImported.length) {
      props.context.notify?.(alreadyImported.join('\n'), 'warning')
    }
    if (failures.length) {
      const summary = created
        ? nt('equipmentImportPartialWithSuccess', { created, failed: failures.length })
        : nt('equipmentImportPartialFailure', { count: failures.length })
      props.context.notify?.(`${summary}\n${failures.join('\n')}`, 'error')
      if (!selectedEquipmentKeys.value.length) selectedEquipmentGroup.value = null
    } else if (created) {
      props.context.notify?.(nt('equipmentAdded', { count: created }), 'success')
      closeEquipmentDialog()
    } else if (alreadyImported.length) {
      if (!selectedEquipmentKeys.value.length) closeEquipmentDialog()
    }
  } finally {
    equipmentImporting.value = false
  }
}

async function createOpticalTrainFromSelection() {
  if (props.context?.apiVersion !== 1) {
    props.context.notify?.(nt('equipmentApiUnavailable'), 'error')
    return
  }
  const selected = equipmentSections.value.flatMap(section => section.devices
    .map((device, index) => ({ section, device, index }))
    .filter(({ section, device, index }) => isEquipmentDeviceSelected(section.key, device, index)))
  const equipmentIds = [...new Set(selected
    .map(({ device }) => device.astrologer_imported?.equipment_id)
    .filter(Number.isInteger))]
  if (!selected.length || selected.some(({ device }) => !Number.isInteger(device.astrologer_imported?.equipment_id))) {
    props.context.notify?.(nt('opticalTrainEquipmentNotImported'), 'warning')
    return
  }
  const createTrain = props.context.host?.opticalTrain?.create
  if (typeof createTrain !== 'function') {
    props.context.notify?.(nt('equipmentApiUnavailable'), 'error')
    return
  }

  equipmentImporting.value = true
  try {
    await createTrain({
      name: opticalTrainName.value.trim(),
      description: '',
      equipment_ids: equipmentIds
    })
    await props.context.host?.opticalTrain?.refresh?.()
    props.context.notify?.(nt('opticalTrainCreated', { name: opticalTrainName.value.trim() }), 'success')
    closeEquipmentDialog()
  } catch (cause) {
    props.context.notify?.(`${nt('opticalTrainCreateFailed')} ${cause?.response?.data?.detail || cause?.message || ''}`.trim(), 'error')
  } finally {
    equipmentImporting.value = false
  }
}

function equipmentCreationError(detail) {
  if (detail === 'nina_equipment_name_category_exists') return nt('equipmentAlreadyExists')
  if (detail === 'nina_equipment_invalid_device') return nt('invalidEquipmentName')
  if (typeof detail === 'string' && /duplicate|already exists/i.test(detail)) {
    return nt('equipmentAlreadyExists')
  }
  if (Array.isArray(detail)) {
    return detail.map(item => item?.msg).filter(Boolean).join(', ') || nt('createFailed')
  }
  return (typeof detail === 'string' && detail) || nt('createFailed')
}

function closeEquipmentDialog() {
  equipmentDialog.value = false
  equipmentError.value = ''
  equipmentLoaded.value = false
  equipmentPayload.value = null
  selectedEquipmentKeys.value = []
  selectedEquipmentGroup.value = null
  equipmentCategory.value = ''
  isSetupImportMode.value = false
  opticalTrainName.value = ''
}

async function openDialog() {
  dialog.value = true
  await loadSessions()
}

async function loadSessions() {
  loading.value = true
  loaded.value = false
  error.value = ''
  hasSession.value = false
  entries.value = []
  selectedIndices.value = []
  try {
    await loadConnectorAddress()
    const response = await fetch('/api/v1/plugins/nina/session/current')
    const payload = await response.json().catch(() => ({}))
    if (!response.ok) {
      if (payload.detail === 'nina_connector_unreachable') throw new Error(nt('unreachable', { address: connectorHostPort() }))
      if (payload.detail === 'nina_connector_not_ready') throw new Error(nt('notReady'))
      if (payload.detail === 'nina_connector_invalid_payload') throw new Error(nt('invalidData'))
      throw new Error(nt('fetchFailed'))
    }
    if (!payload || !Array.isArray(payload.sessions)) throw new Error(nt('invalidData'))
    hasSession.value = payload.has_session === true
    entries.value = payload.sessions.filter(item => item && item.session && typeof item.session.title === 'string')
    selectedIndices.value = entries.value.map((_, index) => index)
    loaded.value = true
  } catch (cause) {
    error.value = cause?.message || nt('fetchFailed')
  } finally {
    loading.value = false
  }
}

async function createSessions() {
  if (props.context?.apiVersion !== 1 || typeof props.context?.host?.sessions?.create !== 'function') {
    error.value = nt('apiUnavailable')
    return
  }
  loading.value = true
  error.value = ''
  let created = 0
  try {
    for (const index of [...selectedIndices.value].sort((a, b) => a - b)) {
      const entry = entries.value[index]
      if (!entry) continue
      await props.context.host.sessions.create({
        ...entry.session,
        notes: nt('importedNote')
      })
      created += 1
      selectedIndices.value = selectedIndices.value.filter(value => value !== index)
    }
    props.context.notify?.(nt('sessionsAdded', { count: created }), 'success')
    close()
  } catch (cause) {
    error.value = cause?.message || nt('createFailed')
    if (created) props.context.notify?.(nt('sessionsAdded', { count: created }), 'success')
  } finally {
    loading.value = false
  }
}

function close() {
  dialog.value = false
  error.value = ''
  loaded.value = false
  entries.value = []
  selectedIndices.value = []
}

onMounted(() => {
  if (isSettingsMount.value) refreshPluginSettings()
})
</script>

<style scoped>
.nina-connector-action__entry {
  padding: 8px 0;
  border-bottom: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
}

.nina-connector-action__equipment-fields {
  margin-bottom: 12px;
}

.nina-connector-action__equipment-section--dark {
  border-width: 1px !important;
  border-color: rgba(190, 202, 232, 0.14) !important;
}

.nina-connector-action__equipment-section--light {
  border-width: 1px !important;
  border-color: rgba(132, 143, 160, 0.18) !important;
}

.nina-connector-action__equipment-section :deep(.v-card-title) {
  font-size: 1rem;
}

.nina-connector-action__equipment-entry {
  padding: 10px 0;
  border-bottom: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
}

.nina-connector-action__equipment-checkbox-hitarea {
  position: relative;
  display: inline-flex;
  width: fit-content;
}

.nina-connector-action__equipment-checkbox-blocker {
  position: absolute;
  inset: 0;
  z-index: 1;
  border: 0;
  padding: 0;
  background: transparent;
  cursor: pointer;
}

.nina-connector-action__equipment-filter {
  padding: 3px 0;
}

.nina-settings {
  display: flex;
  flex-direction: column;
}

.nina-connector-action__cancel--dark {
  color: var(--astro-icon) !important;
  background: rgba(212, 220, 241, 0.08) !important;
  border-color: rgba(190, 202, 232, 0.14) !important;
}

.nina-connector-action__cancel--dark:hover {
  background: rgba(212, 220, 241, 0.14) !important;
}

.nina-connector-action__cancel--light {
  color: var(--astro-icon) !important;
  background: rgba(65, 83, 123, 0.07) !important;
  border-color: rgba(132, 143, 160, 0.18) !important;
}

.nina-connector-action__cancel--light:hover {
  background: rgba(65, 83, 123, 0.12) !important;
}

:deep(.v-theme--dark) .nina-settings {
  --nina-settings-field-background: rgba(212, 220, 241, 0.055);
  --nina-settings-outline: rgba(190, 202, 232, 0.20);
  --nina-settings-outline-hover: rgba(190, 202, 232, 0.34);
}

:deep(.v-theme--light) .nina-settings {
  --nina-settings-field-background: rgba(65, 83, 123, 0.055);
  --nina-settings-outline: rgba(106, 121, 151, 0.24);
  --nina-settings-outline-hover: rgba(74, 116, 223, 0.40);
}

.nina-settings :deep(.v-field) {
  background: var(--nina-settings-field-background) !important;
  border-radius: 10px !important;
  color: var(--astro-text) !important;
}

.nina-settings :deep(.v-field__input) {
  color: var(--astro-text) !important;
}

.nina-settings :deep(.v-label),
.nina-settings :deep(.v-input__details) {
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.nina-settings :deep(.v-field__outline) {
  color: var(--nina-settings-outline) !important;
}

.nina-settings :deep(.v-field:hover .v-field__outline) {
  color: var(--nina-settings-outline-hover) !important;
}

.nina-settings :deep(.v-field--focused .v-field__outline) {
  color: var(--astro-primary) !important;
}

</style>
