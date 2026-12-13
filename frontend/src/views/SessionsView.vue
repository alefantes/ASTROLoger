<!--ASTROLoger\frontend\src\views\SessionsView.vue-->

<template>
  <v-container fluid class="px-6 px-md-8 px-lg-12">
    <v-row>
      <v-col cols="auto">
        <v-btn color="primary" @click="openForm()">{{ $t('session.add') }}</v-btn>
      </v-col>
      <v-col cols="auto">
        <PluginMount zone="sessions_list_actions" :context="pluginContext" class="sessions-plugin-mount" />
      </v-col>
    </v-row>
    <v-row v-if="sortedSessions.length === 0">
      <v-col class="text-center py-10">
        <v-icon size="64" color="grey">
          mdi-telescope
        </v-icon>
        <div class="text-h6 mt-3">
          {{ $t('session.empty') }}
        </div>
        <div class="text-body-2 text-medium-emphasis">
          {{ $t('session.emptyDescription') }}
        </div>
      </v-col>
    </v-row>
    <v-row ref="sessionsGridRef" align="start">
      <v-col
        v-for="sess in paginatedSessions"
        :key="sess.id"
        class="session-card-column"
        :class="{ 'session-card-column--expanded': expandedSessionIds.has(sess.id) }"
        :data-session-id="sess.id"
        :style="getSessionCardColumnStyle(sess.id)"
        cols="12"
        md="6"
      >
        <SessionCard
          :session="sess"
          @card-click="handleCardClick"
          @favorite="toggleFavorite"
          @edit="openForm"
          @delete="deleteItem"
          @copy="copySessionToNew"
          @open-photo="openFullscreen"
          @notes-expanded="handleNotesExpanded"
          :show-copy-button="true"
          :show-delete-button="true"
        />
      </v-col>
    </v-row>

    <v-row v-if="totalPages > 1">
      <v-col class="d-flex justify-center">
        <v-pagination
          v-model="currentPage"
          :length="totalPages"
          :total-visible="7"
          prev-icon="mdi-chevron-left"
          next-icon="mdi-chevron-right"
        ></v-pagination>
      </v-col>
    </v-row>

    <PhotoViewer
      v-model="photoViewerVisible"
      :photos="currentPhotos"
      :initial-index="currentPhotoIndex"
      @map-preview-updated="handleMapPreviewUpdated"
    />

    <v-dialog v-model="showForm" content-class="d-flex align-center justify-center" @click:outside="closeForm">
      <SessionForm
        ref="sessionFormRef"
        :session="selected"
        :isEdit="!!selected"
        @save="saveSession"
        @close="closeForm"
      />
    </v-dialog>

    <ConfirmDeleteDialog
      v-model="confirmDelete"
      :title="$t('session.confirmDelete')"
      :confirm="$t('common.delete')"
      @confirm="confirmDeleteSession"
    />
  </v-container>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, inject, watch, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
//import DOMPurify from 'dompurify'

import { useSessionStore } from '../stores/sessionStore'
import { useEquipmentStore } from '../stores/equipmentStore'
import { useOpticalTrainStore } from '../stores/opticalTrainStore'
import { useSettingsStore } from '../stores/settingsStore'
import SessionForm from '../components/SessionForm.vue'
import PhotoViewer from '../components/PhotoViewer.vue'
import SessionCard from '../components/SessionCard.vue'
import PluginMount from '../plugins/PluginMount.vue'
import ConfirmDeleteDialog from '../components/elements/ConfirmDeleteDialog.vue'


const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const sessionStore = useSessionStore()
const equipmentStore = useEquipmentStore()
const trainStore = useOpticalTrainStore()
const settingsStore = useSettingsStore()
const showForm = ref(false)
const selected = ref(null)
const photoViewerVisible = ref(false)
const currentPhotos = ref([])
const currentPhotoIndex = ref(0)
const confirmDelete = ref(false)
const sessionToDelete = ref(null)
//const expandedNotes = reactive({})
const sessionFormRef = ref(null)
const sessionsGridRef = ref(null)
const expandedSessionIds = ref(new Set())
const sessionCardHeights = ref({})
const sessionCardHeightsReady = ref(false)
let resizeTimer = null

const showToast = inject('showToast')
const pluginContext = {
  apiVersion: 1,
  host: { sessions: { create: (data) => sessionStore.addSession(data) } },
  notify: (message, kind) => showToast?.(message, kind)
}

//const NOTES_CHAR_LIMIT = 200
const currentPage = ref(1)

const itemsPerPage = computed(() => settingsStore.itemsPerPage)

const sortedSessions = computed(() => {
  return [...sessionStore.items].sort((a, b) => {
    const dateA = a.start_time ? new Date(a.start_time) : new Date(a.created_at)
    const dateB = b.start_time ? new Date(b.start_time) : new Date(b.created_at)
    return dateB - dateA // новые сессии сверху
  })
})

const totalPages = computed(() => Math.ceil(sortedSessions.value.length / itemsPerPage.value))

const paginatedSessions = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage.value
  const end = start + itemsPerPage.value
  return sortedSessions.value.slice(start, end)
})

watch(() => sessionStore.items.length, () => {
  if (currentPage.value > totalPages.value && totalPages.value > 0) {
    currentPage.value = totalPages.value
  } else if (totalPages.value === 0) {
    currentPage.value = 1
  }
})

watch(paginatedSessions, () => {
  expandedSessionIds.value = new Set()
  updateSessionCardHeights()
}, { flush: 'post' })

watch(itemsPerPage, () => {
  expandedSessionIds.value = new Set()
  updateSessionCardHeights()
})


function openFullscreen(photos, index) {
  if (!photos || photos.length === 0) return
  currentPhotos.value = photos
  currentPhotoIndex.value = index
  photoViewerVisible.value = true
}

function handleMapPreviewUpdated(payload) {
  if (!payload?.session_id || !Array.isArray(payload.photos)) return
  currentPhotos.value = payload.photos
  sessionStore.setSessionPhotos(payload.session_id, payload.photos)
}

function getSessionCardColumnStyle(id) {
  const height = sessionCardHeights.value[id]
  const visibilityStyle = sessionCardHeightsReady.value ? {} : { visibility: 'hidden' }
  if (!height) return visibilityStyle
  if (expandedSessionIds.value.has(id)) {
    return { ...visibilityStyle, minHeight: `${height}px` }
  }
  return { ...visibilityStyle, height: `${height}px` }
}

function handleNotesExpanded(id, isExpanded) {
  const next = new Set(expandedSessionIds.value)
  if (isExpanded) next.add(id)
  else next.delete(id)
  expandedSessionIds.value = next
  if (!isExpanded) updateSessionCardHeights()
}

async function updateSessionCardHeights() {
  await nextTick()
  if (expandedSessionIds.value.size > 0) return
  sessionCardHeightsReady.value = false
  const root = sessionsGridRef.value?.$el || sessionsGridRef.value
  if (!root) {
    sessionCardHeightsReady.value = true
    return
  }
  const columns = Array.from(root.querySelectorAll('.session-card-column'))
  if (!columns.length) {
    sessionCardHeightsReady.value = true
    return
  }
  const reset = {}
  columns.forEach((column) => {
    const id = column.dataset.sessionId
    if (id) reset[id] = undefined
  })
  sessionCardHeights.value = reset
  await nextTick()

  const rows = new Map()
  columns.forEach((column) => {
    const top = Math.round(column.offsetTop)
    if (!rows.has(top)) rows.set(top, [])
    rows.get(top).push(column)
  })

  const heights = {}
  rows.forEach((rowColumns) => {
    const maxHeight = Math.max(...rowColumns.map(column => column.offsetHeight))
    rowColumns.forEach((column) => {
      const id = column.dataset.sessionId
      if (id) heights[id] = maxHeight
    })
  })
  sessionCardHeights.value = heights
  await nextTick()
  sessionCardHeightsReady.value = true
}

function onSessionCardsResize() {
  clearTimeout(resizeTimer)
  resizeTimer = setTimeout(updateSessionCardHeights, 120)
}

function openForm(sess = null) {
  selected.value = sess ? { ...sess } : null
  showForm.value = true
}

function handleCardClick(sess) {
  router.push(`/sessions/${sess.id}`)
}

function closeForm() {
  showForm.value = false
  selected.value = null
  // Если текущий маршрут содержит /edit, перенаправляем на просмотр сессии
  if (route.path.includes('/edit') && route.params.id) {
    router.push(`/sessions/${route.params.id}`)
  } else if (route.path === '/sessions' && !route.params.id) {
    // Остаёмся на списке, ничего не делаем
  } else {
    // Если по какой-то причине маршрут другой, просто идём на список
    router.push('/sessions')
  }
}


async function toggleFavorite(id) {
  const success = await sessionStore.toggleFavorite(id)
  if (success) {
    showToast?.(t('favorites.updated'), 'success')
  } else {
    showToast?.(t('favorites.updateError'), 'error')
  }
}



async function saveSession(sessionData, files) {
  let savedSession
  try {
    if (selected.value && selected.value.id) {
      savedSession = await sessionStore.updateSession(selected.value.id, sessionData)
      showToast?.(t('session.updated'), 'success')
    } else {
      savedSession = await sessionStore.addSession(sessionData)
      showToast?.(t('session.created'), 'success')
    }
  } catch (error) {
    console.error(error)
    showToast?.(t('session.saveError'), 'error')
    return
  }
  if (files && files.length > 0 && savedSession && savedSession.id) {
    for (const file of files) {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('description', '')
      try {
        await axios.post(`/api/v1/upload/session/${savedSession.id}`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
      } catch (err) {
        console.error(err)
        showToast?.(t('session.uploadError'), 'error')
      }
    }
    await sessionStore.fetchSessions()
  }
  showForm.value = false
  selected.value = null
  if (savedSession && savedSession.id) {
    router.push(`/sessions/${savedSession.id}`)
  } else {
    router.push('/sessions')
  }
}

function deleteItem(id) {
  sessionToDelete.value = id
  confirmDelete.value = true
}

async function confirmDeleteSession() {
  const id = sessionToDelete.value
  if (id === null) return

  confirmDelete.value = false
  sessionToDelete.value = null

  try {
    await sessionStore.deleteSession(id)
    showToast?.(t('session.deleted'), 'success')
  } catch (error) {
    console.error(error)
    showToast?.(t('session.deleteError'), 'error')
  }
}

// ========== ОТКРЫТИЕ РЕДАКТИРОВАНИЯ ПО ПАРАМЕТРУ МАРШРУТА ==========
async function openEditForSessionId(sessionId) {
  const session = sessionStore.items.find(s => s.id === parseInt(sessionId))
  if (session) {
    selected.value = { ...session }
    showForm.value = true
  } else {
    await sessionStore.fetchSessions()
    const found = sessionStore.items.find(s => s.id === parseInt(sessionId))
    if (found) {
      selected.value = { ...found }
      showForm.value = true
    } else {
      console.error('Session not found')
      router.push('/sessions')
    }
  }
}

watch(() => route.params.id, async (id) => {
  if (id && route.path.includes('/edit')) {
    await openEditForSessionId(id)
  }
}, { immediate: true })

onMounted(async () => {
  await equipmentStore.fetchEquipment()
  await trainStore.fetchTrains()
  await sessionStore.fetchSessions()
  if (route.params.id && route.path.includes('/edit')) {
    await openEditForSessionId(route.params.id)
  }
  await updateSessionCardHeights()
  window.addEventListener('resize', onSessionCardsResize)
})

onBeforeUnmount(() => {
  clearTimeout(resizeTimer)
  window.removeEventListener('resize', onSessionCardsResize)
})


// Копирование сессии в новую (без экспозиций, заметок и фото)
function copySessionToNew(sess) {
  const copyData = {
    title: `${sess.title} (копия)`,
    object_name: sess.object_name || '',
    catalog_object_id: sess.catalog_object_id ?? null,
    ra: sess.ra || '',
    dec: sess.dec || '',
    location_name: sess.location_name || '',
    latitude: sess.latitude ?? null,
    longitude: sess.longitude ?? null,
    elevation: sess.elevation ?? null,
    start_time: sess.start_time || '',
    end_time: sess.end_time || '',
    weather_temp: sess.weather_temp ?? null,
    weather_humidity: sess.weather_humidity ?? null,
    weather_clouds: sess.weather_clouds || '',
    seeing: sess.seeing || '',
    train_id: sess.train?.id || null,
    equipment_ids: sess.equipment ? sess.equipment.map(e => e.id) : [],
  }
  selected.value = copyData
  showForm.value = true
}


</script>

<style scoped>
.sessions-plugin-mount {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: 12px;
}

.sessions-plugin-mount :deep(.plugin-mount-item) {
  margin-bottom: 0;
}

.session-card-column {
  display: flex;
}

.session-card-column :deep(.session-card) {
  width: 100%;
}
</style>
