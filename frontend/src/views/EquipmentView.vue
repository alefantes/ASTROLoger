<!--ASTROLoger\frontend\src\views\EquipmentView.vue-->

<template>
  <v-container fluid class="equipment-view">
    <v-row>
      <!-- ЛЕВАЯ КОЛОНКА: Сетапы -->
<!-- ЛЕВАЯ КОЛОНКА: Сетапы -->
      <v-col cols="6" v-if="hasEquipment">
        <div class="equipment-view__actions">
          <v-btn color="primary" @click="openTrainForm()">
            {{ $t('equipment.addTrain') }}
          </v-btn>
          <PluginMount zone="optical_train_list_actions" :context="pluginContext" class="equipment-view__plugin-mount" />
        </div>

        <v-card class="equipment-section-card">
          <v-card-title class="equipment-section-title">
            <v-icon class="mr-2">mdi-telescope</v-icon>
            {{ $t('equipment.opticalTrains') }}
          </v-card-title>

          <v-card-text>
            <v-list>
              <v-list-item v-for="train in trainStore.items" :key="train.id">
                <template v-slot:prepend>
                  <v-tooltip location="right" :open-delay="10">
                    <template v-slot:activator="{ props }">
                      <v-icon v-bind="props" style="cursor: help;">
                        mdi-hexagon-multiple-outline
                      </v-icon>
                    </template>

                    <div>
                      <div class="text-subtitle-2 mb-1">
                        {{ $t('equipment.trainComposition') }}
                      </div>

                      <div v-if="train.equipment && train.equipment.length">
                        <ul class="pl-3 mb-0">
                          <li v-for="eq in train.equipment" :key="eq.id">
                            {{ getCategoryName(eq.category) || $t('equipment.categories.uncategorized') }}: {{ eq.name }}
                          </li>
                        </ul>
                      </div>

                      <div v-else class="text-caption">
                        {{ $t('equipment.noEquipment') }}
                      </div>
                    </div>
                  </v-tooltip>
                </template>

                <v-list-item-title>
                  {{ train.name }}
                </v-list-item-title>

                <v-list-item-subtitle>
                  {{ train.description }}
                </v-list-item-subtitle>

                <template v-slot:append>
                  <v-btn
                    icon
                    variant="text"
                    class="equipment-action-btn"
                    @click="editTrain(train)"
                  >
                    <v-icon>mdi-pencil</v-icon>
                  </v-btn>

                  <v-btn
                    icon
                    variant="text"
                    class="equipment-action-btn"
                    :title="$t('equipment.copyToNew')"
                    @click="copyTrainToNew(train)"
                  >
                    <v-icon>mdi-content-duplicate</v-icon>
                  </v-btn>

                  <v-btn
                    icon
                    variant="text"
                    class="equipment-delete-btn"
                    @click="deleteTrain(train.id)"
                  >
                    <v-icon>mdi-delete</v-icon>
                  </v-btn>
                </template>
              </v-list-item>

              <v-list-item v-if="trainStore.items.length === 0">
                <v-list-item-title class="text-center text-grey">
                  {{ $t('equipment.noTrains') }}
                </v-list-item-title>
              </v-list-item>
            </v-list>
          </v-card-text>
        </v-card>
      </v-col>
      <!-- ПРАВАЯ КОЛОНКА: Оборудование (каждая категория в отдельной панели) -->
      <v-col :cols="hasEquipment ? 6 : 12">
        <!-- Общая кнопка добавления оборудования -->
        <div class="equipment-view__actions">
          <v-btn color="primary" @click="openEquipmentForm()">{{ $t('equipment.add') }}</v-btn>
          <PluginMount zone="equipment_list_actions" :context="pluginContext" class="equipment-view__plugin-mount" />
        </div>
        
      <template v-if="hasEquipment">
        <v-expansion-panels v-model="panelRight" multiple>
          <v-expansion-panel
            v-for="(group, category) in groupedEquipment"
            :key="category"
            :value="category"
          >
            <v-expansion-panel-title>
              <v-icon left class="mr-2">{{ getCategoryIconByKey(category) }}</v-icon>
              {{ category }}
              <template v-slot:actions>
                <v-badge
                  v-if="group.length"
                  :content="group.length"
                  class="equipment-badge"
                  inline
                />
              </template>
            </v-expansion-panel-title>

            <v-expansion-panel-text>
              <v-list>
                <v-list-item v-for="item in group" :key="item.id">
                  <template v-slot:prepend>
                    <v-tooltip location="right" :open-delay="10">
                      <template v-slot:activator="{ props }">
                        <v-icon v-bind="props" style="cursor: help;">
                          {{ getCategoryIcon(item.category) }}
                        </v-icon>
                      </template>
                      <div>
                        <div class="text-subtitle-2 mb-1">{{ $t('equipment.detailsTitle') }}</div>
                        <div><strong>{{ $t('equipment.name') }}</strong> {{ item.name }}</div>
                        <div><strong>{{ $t('equipment.category') }}</strong> {{ getCategoryName(item.category) }}</div>
                        <div v-if="item.brand"><strong>{{ $t('equipment.brand') }}</strong> {{ item.brand }}</div>
                        <div v-if="item.model"><strong>{{ $t('equipment.model') }}</strong> {{ item.model }}</div>
                        <div v-if="item.notes"><strong>{{ $t('equipment.notes') }}</strong> {{ item.notes }}</div>
                      </div>
                    </v-tooltip>
                  </template>

                  <v-list-item-title>{{ item.name }}</v-list-item-title>

                  <v-list-item-subtitle>
                    {{ getCategoryName(item.category) }} - {{ item.brand }} {{ item.model }}
                  </v-list-item-subtitle>

                  <template v-slot:append>
                    <v-btn icon variant="text"  @click="editEquipment(item)">
                      <v-icon>mdi-pencil</v-icon>
                    </v-btn>

                    <v-btn icon variant="text" @click="copyEquipmentToNew(item)" :title="$t('equipment.copyToNew')">
                      <v-icon>mdi-content-duplicate</v-icon>
                    </v-btn>

                    <v-btn icon variant="text" color="error" @click="deleteEquipment(item.id)">
                      <v-icon>mdi-delete</v-icon>
                    </v-btn>
                  </template>
                </v-list-item>
              </v-list>
            </v-expansion-panel-text>
          </v-expansion-panel>
        </v-expansion-panels>
      </template>
      <div v-else class="text-center py-10">
        <v-icon size="64" color="grey">
          mdi-telescope
        </v-icon>
        <div class="text-h6 mt-3">
          {{ $t('equipment.noEquipment') }}
        </div>
        <div class="text-body-2 text-medium-emphasis">
          {{ $t('equipment.addFirstEquipment') }}
        </div>
      </div>
      </v-col>
    </v-row>

    <!-- Диалоги -->
    <v-dialog v-model="showEquipmentForm" max-width="600">
      <EquipmentForm :equipment="selectedEquipment" :isEdit="!!selectedEquipment" @save="saveEquipment" @close="showEquipmentForm=false" />
    </v-dialog>
    <v-dialog v-model="showTrainForm" max-width="600">
      <OpticalTrainForm :train="selectedTrain" :isEdit="!!selectedTrain" @save="saveTrain" @close="showTrainForm=false" />
    </v-dialog>
    <ConfirmDeleteDialog
      v-model="showTrainDeleteConfirm"
      :title="$t('equipment.confirmDeleteTrain')"
      :confirm="$t('common.delete')"
      @confirm="confirmDeleteTrain"
    />
    <ConfirmDeleteDialog
      v-model="showEquipmentDeleteConfirm"
      :title="$t('equipment.confirmDeleteEquipment')"
      :confirm="$t('common.delete')"
      @confirm="confirmDeleteEquipment"
    />
  </v-container>
</template>

<script setup>
import { ref, onMounted, computed, inject } from 'vue'
import { useI18n } from 'vue-i18n'
import { useEquipmentStore } from '../stores/equipmentStore'
import { useOpticalTrainStore } from '../stores/opticalTrainStore'
import EquipmentForm from '../components/EquipmentForm.vue'
import OpticalTrainForm from '../components/OpticalTrainForm.vue'
import ConfirmDeleteDialog from '../components/elements/ConfirmDeleteDialog.vue'
import PluginMount from '../plugins/PluginMount.vue'

const { t } = useI18n()
const hasEquipment = computed(() => equipmentStore.items.length > 0)

const equipmentStore = useEquipmentStore()
const trainStore = useOpticalTrainStore()
const showToast = inject('showToast')
const pluginContext = {
  apiVersion: 1,
  host: {
    equipment: { create: (data) => equipmentStore.addEquipment(data), refresh: () => equipmentStore.fetchEquipment() },
    opticalTrain: { create: (data) => trainStore.addTrain(data), refresh: () => trainStore.fetchTrains() }
  },
  notify: (message, kind) => showToast?.(message, kind)
}

const panelRight = ref([])

const showEquipmentForm = ref(false)
const selectedEquipment = ref(null)
const showTrainForm = ref(false)
const selectedTrain = ref(null)
const showTrainDeleteConfirm = ref(false)
const trainToDelete = ref(null)
const showEquipmentDeleteConfirm = ref(false)
const equipmentToDelete = ref(null)


function getCategoryName(categoryKey) {
  if (!categoryKey) return ''
  const categoryNames = {
    telescope: t('equipment.categories.telescope'),
    camera: t('equipment.categories.camera'),
    mount: t('equipment.categories.mount'),
    filter: t('equipment.categories.filter'),
    accessory: t('equipment.categories.accessory'),
    guide: t('equipment.categories.guide'),
    filter_wheel: t('equipment.categories.filter_wheel'),
    focuser: t('equipment.categories.focuser'),
    pc: t('equipment.categories.pc'),
    rotator: t('equipment.categories.rotator'),
    flat: t('equipment.categories.flat'),
    corrector: t('equipment.categories.corrector'), 
  }
  return categoryNames[categoryKey] || categoryKey
}

function getCategoryIcon(categoryKey) {
  switch (categoryKey) {
    case 'camera':
      return 'mdi-camera'
    case 'telescope':
      return 'mdi-telescope'
    case 'mount':
      return 'mdi-floor-lamp-torchiere-variant-outline'
    case 'filter':
      return 'mdi-circle-opacity'
    case 'accessory':
      return 'mdi-swap-vertical-variant'
    case 'guide':
      return 'mdi-image-filter-center-focus-strong'
    case 'pc':
      return 'mdi-desktop-tower'
    case 'filter_wheel':
      return 'mdi-dots-circle'
    case 'focuser':
      return 'mdi-focus-auto'
    case 'rotator':
      return 'mdi-rotate-360'
    case 'flat':
      return 'mdi-wall-sconce-flat-outline'
    case 'corrector':
      return 'mdi-transfer-right'    
    default:
      return 'mdi-help-rhombus'
  }
}

function getCategoryIconByKey(categoryName) {
  const categoryMap = {
    [t('equipment.categories.telescope')]: 'mdi-telescope',
    [t('equipment.categories.camera')]: 'mdi-camera',
    [t('equipment.categories.mount')]: 'mdi-floor-lamp-torchiere-variant-outline',
    [t('equipment.categories.filter')]: 'mdi-circle-opacity',
    [t('equipment.categories.accessory')]: 'mdi-swap-vertical-variant',
    [t('equipment.categories.guide')]: 'mdi-image-filter-center-focus-strong',
    [t('equipment.categories.filter_wheel')]: 'mdi-dots-circle',
    [t('equipment.categories.pc')]: 'mdi-desktop-tower',
    [t('equipment.categories.focuser')]: 'mdi-focus-auto',
    [t('equipment.categories.rotator')]: 'mdi-rotate-360',
    [t('equipment.categories.flat')]: 'mdi-wall-sconce-flat-outline',
    [t('equipment.categories.corrector')]: 'mdi-transfer-right',    
    [t('equipment.categories.uncategorized')]: 'mdi-help-rhombus'
  }
  return categoryMap[categoryName] || 'mdi-help-rhombus'
}

const groupedEquipment = computed(() => {
  const groups = {}
  for (const item of equipmentStore.items) {
    const category = getCategoryName(item.category) || t('equipment.categories.uncategorized')
    if (!groups[category]) {
      groups[category] = []
    }
    groups[category].push(item)
  }
  const sortedGroups = {}
  Object.keys(groups).sort().forEach(key => {
    sortedGroups[key] = groups[key]
  })
  return sortedGroups
})

onMounted(async () => {
  await equipmentStore.fetchEquipment()
  await trainStore.fetchTrains()
})

function openEquipmentForm(equip = null) {
  selectedEquipment.value = equip ? { ...equip } : null
  showEquipmentForm.value = true
}

async function saveEquipment(data, setError) {
  try {
    if (selectedEquipment.value?.id) {
      // Есть id – обновляем
      await equipmentStore.updateEquipment(selectedEquipment.value.id, data)
      showToast?.(t('equipment.updateEquipmentSuccess'), 'success')
    } else {
      // Нет id – создаём новый
      await equipmentStore.addEquipment(data)
      showToast?.(t('equipment.createEquipmentSuccess'), 'success')
    }
    showEquipmentForm.value = false
    selectedEquipment.value = null
  } catch (error) {
    if (error.response?.status === 400) {
      setError(error.response.data.detail || t('common.error'))
    } else {
      setError(t('equipment.saveEquipmentError'))
    }
  }
}

function deleteEquipment(id) {
  equipmentToDelete.value = id
  showEquipmentDeleteConfirm.value = true
}

async function confirmDeleteEquipment() {
  const id = equipmentToDelete.value
  if (id === null) return

  showEquipmentDeleteConfirm.value = false
  equipmentToDelete.value = null

  try {
    await equipmentStore.deleteEquipment(id)
    showToast?.(t('equipment.deleteEquipmentSuccess'), 'success')
  } catch (error) {
    console.error(error)
    if (error.response?.status === 409) {
      const detail = error.response.data?.detail
      const messageKey = detail === 'Equipment cannot be deleted because it is used in optical trains'
        ? 'equipment.cannotDeleteEquipmentInUse'
        : 'equipment.cannotDeleteEquipmentInUseBySession'
      showToast?.(t(messageKey), 'error')
    } else {
      showToast?.(t('equipment.deleteEquipmentError'), 'error')
    }
  }
}

function editEquipment(item) {
  openEquipmentForm(item)
}

function openTrainForm(train = null) {
  selectedTrain.value = train ? { ...train } : null
  showTrainForm.value = true
}


async function saveTrain(data, setError) {
  try {
    if (selectedTrain.value?.id) {
      await trainStore.updateTrain(selectedTrain.value.id, data)
    } else {
      await trainStore.addTrain(data)
    }
    showToast?.(t('equipment.saveTrainSuccess'), 'success')
    showTrainForm.value = false
    selectedTrain.value = null
  } catch (error) {
    if (error.response?.status === 400) {
      setError(error.response.data.detail || t('common.error'))
    } else {
      setError(t('equipment.saveTrainError'))
    }
  }
}


function deleteTrain(id) {
  trainToDelete.value = id
  showTrainDeleteConfirm.value = true
}

async function confirmDeleteTrain() {
  const id = trainToDelete.value
  if (id === null) return

  showTrainDeleteConfirm.value = false
  trainToDelete.value = null

  try {
    await trainStore.deleteTrain(id)
    showToast?.(t('equipment.deleteTrainSuccess'), 'success')
  } catch (error) {
    console.error(error)
    if (error.response?.status === 409) {
      showToast?.(t('equipment.cannotDeleteTrainInUse'), 'error')
    } else {
      showToast?.(t('equipment.deleteTrainError'), 'error')
    }
  }
}

function editTrain(train) {
  openTrainForm(train)
}


// Копирование оптической схемы (сетапа)
function copyTrainToNew(train) {
  const copyData = {
    name: `${train.name} ${t('equipment.copySuffix')}`,
    description: train.description || '',
    equipment: train.equipment ? [...train.equipment] : []   // копируем массив объектов оборудования
  }
  selectedTrain.value = copyData
  showTrainForm.value = true
}


// Копирование оборудования
function copyEquipmentToNew(item) {
  const copyData = {
    name: `${item.name} ${t('equipment.copySuffix')}`,
    category: item.category,
    brand: item.brand || '',
    model: item.model || '',
    notes: item.notes || ''
  }
  selectedEquipment.value = copyData  // нет id!
  showEquipmentForm.value = true
}

</script>

<style scoped>
.equipment-view__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.equipment-view__plugin-mount {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.equipment-view__actions :deep(.plugin-mount-item) {
  margin-bottom: 0;
}
</style>
