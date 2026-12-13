<!--ASTROLoger\frontend\src\views\FavoritesView.vue-->


<template>
  <v-container fluid class="px-6 px-md-8 px-lg-12">
    <!--v-row align="stretch">
      <v-col v-for="sess in paginatedSessions" :key="sess.id" cols="12" md="6">
        <v-card class="session-card" style="height: 100%; display: flex; flex-direction: column;">
          <div class="card-click-area" style="flex: 1;" @click="handleCardClick(sess, $event)">
            <v-row no-gutters>
              <v-col cols="8" class="pa-3">
                <template v-if="sess.title && sess.title.length > 30">
                  <v-tooltip location="top">
                    <template v-slot:activator="{ props }">
                      <v-card-title class="pa-0 mb-2" v-bind="props">{{ sess.title }}</v-card-title>
                    </template>
                    <span>{{ sess.title }}</span>
                  </v-tooltip>
                </template>
                <v-card-title v-else class="pa-0 mb-2">{{ sess.title }}</v-card-title>
                <v-card-subtitle class="pa-0 mb-2">
                  {{ formatDate(sess.start_time) }}
                  <span v-if="sess.end_time"> — {{ formatDate(sess.end_time) }}</span>
                </v-card-subtitle>
                <div class="text-body-2 mb-1">
                  <div><strong>{{ $t('session.objectName') }}:</strong> {{ sess.object_name ? sess.object_name : '-' }}</div>
                  <div><strong>{{ $t('session.location') }}:</strong>{{ sess.location_name}} {{ sess.latitude ? sess.latitude : '-' }}  / {{ sess.longitude ? sess.longitude : '-' }}</div>
                  <div v-if="sess.ra && sess.dec">
                    <strong>{{ $t('session.ra') }}, {{ $t('session.dec') }}:</strong> <br>{{ formatRA(sess.ra) }} / {{ formatDec(sess.dec) }}
                  </div>
                  <div>
                    <strong>{{ $t('session.equipment') }}:</strong>
                    <span v-if="sess.train && sess.train.equipment && sess.train.equipment.length"><br>
                      {{ $t('session.trainEquipment') }}: {{ sess.train.equipment.map(e=>e.name).join(', ') }}
                    </span>
                    <span v-if="sess.equipment && sess.equipment.length">
                      <span v-if="sess.train && sess.train.equipment && sess.train.equipment.length"> </span><br>
                      {{ $t('session.additionalEquipment') }}: {{ sess.equipment.map(e=>e.name).join(', ') }}
                    </span>
                    <span v-if="(!sess.train || !sess.train.equipment || !sess.train.equipment.length) && (!sess.equipment || !sess.equipment.length)">
                      -
                    </span>
                  </div>
                  <div>
                    <strong>{{ $t('session.weather') }}:</strong>
                    <span v-if="sess.weather_temp !== null && sess.weather_temp !== undefined">{{ sess.weather_temp }}°C</span>
                    <span v-else>-</span>
                    <span v-if="sess.weather_clouds">, {{ $t(`weather.${sess.weather_clouds}`) }}</span>
                    <span v-else-if="!sess.weather_clouds && (sess.weather_temp !== null && sess.weather_temp !== undefined)"></span>
                    <span v-else-if="!sess.weather_clouds && (sess.weather_temp === null || sess.weather_temp === undefined)"> -</span>
                  </div>
                  <div><strong>{{ $t('session.seeing') }}:</strong> {{ sess.seeing ? $t(`seeing.${sess.seeing}`) : '-' }}</div>

                  <div v-if="sess.exposures && sess.exposures.length">
                    <strong>{{ $t('session.framesExposure') }}:</strong>
                    {{ getTotalExposures(sess.exposures).totalFrames }} /
                    {{ getTotalExposures(sess.exposures).totalDuration }} с
                  </div>
                  <div v-else-if="sess.frame_count !== null || sess.exposure !== null">
                    <strong>{{ $t('session.framesExposure') }}:</strong>
                    {{ sess.frame_count ?? '-' }} / {{ sess.exposure !== null ? sess.exposure + 's' : '-' }}
                  </div>
                  <div v-if="sess.notes" class="mt-2">
                    <strong>{{ $t('session.notes') }}:</strong>
                    <div :class="['notes-content', { collapsed: !expandedNotes[sess.id] }]">
                      <div v-html="renderHtml(sess.notes)"></div>
                    </div>
                    <v-btn
                      v-if="isNotesLong(sess.notes)"
                      variant="text"
                      density="compact"
                      size="small"
                      class="text-caption mt-1"
                      @click.stop="toggleNotes(sess.id)"
                    >
                      {{ expandedNotes[sess.id] ? $t('common.less') : $t('common.more') }}
                    </v-btn>
                  </div>
                </div>
              </v-col>
              <v-col cols="4" class="pa-2">
                <div v-if="sess.photos && sess.photos.length > 0" class="preview-container" @click.stop="openFullscreen(sess.photos, 0)">
                  <v-img :src="sess.photos[0].preview_url || '/placeholder.png'" height="120" cover class="rounded"></v-img>
                  <div class="text-caption text-center mt-1">{{ $t('session.clickToZoom') }}</div>
                </div>
                <div v-else class="d-flex justify-center align-center" style="height: 120px;">
                  <v-icon size="48" color="grey-lighten-1">mdi-image-off</v-icon>
                </div>
              </v-col>
            </v-row>
          </div>
          <v-card-actions class="pt-0" @click.stop>

            <v-btn  
              :color="sess.is_favorite ? 'yellow-darken-4' : ''"
              icon 
              variant="text" 
              @click.stop="toggleFavorite(sess.id)"
              >
              <v-icon>{{ sess.is_favorite ? 'mdi-star' : 'mdi-star-outline' }}</v-icon>
            </v-btn>
            <v-btn color="" icon @click="openForm(sess)"><v-icon>mdi-pencil</v-icon></v-btn>
            <v-btn color="error" icon @click="deleteItem(sess.id)"><v-icon>mdi-delete</v-icon></v-btn>
            <v-spacer></v-spacer>
            <span class="text-caption text-grey">{{ formatDateShort(sess.created_at) }}</span>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row-->


    <v-row v-if="sortedSessions.length === 0">
      <v-col class="text-center py-10">
        <v-icon size="64" color="grey">mdi-star-off-outline</v-icon>
        <div class="text-h6 mt-3">
          {{ $t('favorites.empty') }}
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
          @open-photo="openFullscreen"
          @notes-expanded="handleNotesExpanded"
          :show-copy-button="false"
          :show-delete-button="false"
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

  </v-container>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, inject, watch, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

import { useSessionStore } from '../stores/sessionStore'
import { useEquipmentStore } from '../stores/equipmentStore'
import { useOpticalTrainStore } from '../stores/opticalTrainStore'
import { useSettingsStore } from '../stores/settingsStore'
import SessionCard from '../components/SessionCard.vue'
import SessionForm from '../components/SessionForm.vue'
import PhotoViewer from '../components/PhotoViewer.vue'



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
//const expandedNotes = reactive({})
const sessionFormRef = ref(null)
const sessionsGridRef = ref(null)
const expandedSessionIds = ref(new Set())
const sessionCardHeights = ref({})
const sessionCardHeightsReady = ref(false)
let resizeTimer = null

const showToast = inject('showToast')

//const NOTES_CHAR_LIMIT = 200
const currentPage = ref(1)

const itemsPerPage = computed(() => settingsStore.itemsPerPage)

const sortedSessions = computed(() => {
  return [...sessionStore.items]
    .filter(s => s.is_favorite)
    .sort((a, b) => {
      const dateA = a.start_time ? new Date(a.start_time) : new Date(a.created_at)
      const dateB = b.start_time ? new Date(b.start_time) : new Date(b.created_at)
      return dateB - dateA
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

// ========== ФУНКЦИИ ДЛЯ ЗАМЕТОК ==========
/*function stripHtml(html) {
  if (!html) return ''
  const div = document.createElement('div')
  div.innerHTML = html
  return div.textContent || div.innerText || ''
}

function countLines(html) {
  if (!html) return 0
  let text = html
    .replace(/<p[^>]*>/gi, '\n')
    .replace(/<\/p>/gi, '\n')
    .replace(/<div[^>]*>/gi, '\n')
    .replace(/<\/div>/gi, '\n')
    .replace(/<br[^>]*>/gi, '\n')
    .replace(/<li[^>]*>/gi, '\n• ')
    .replace(/<\/li>/gi, '\n')
  text = text.replace(/<[^>]+>/g, '')
  text = text.replace(/\n+/g, '\n')
  text = text.trim()
  if (text.length === 0) return 0
  return text.split('\n').length
}

function renderHtml(html) {
  if (!html) return ''
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ['b', 'strong', 'i', 'em', 'u', 's', 'p', 'br', 'ul', 'ol', 'li', 'a', 'h3', 'h4', 'pre', 'code', 'blockquote'],
    ALLOWED_ATTR: ['href', 'target', 'rel']
  })
}

function isNotesLong(html) {
  if (!html) return false
  const text = stripHtml(html)
  const lines = countLines(html)
  return (text.length > NOTES_CHAR_LIMIT) || (lines > 3)
}

function toggleNotes(id) {
  expandedNotes[id] = !expandedNotes[id]
}
  */
// =====================================

// ========== ФОРМАТИРОВАНИЕ RA/DEC ==========
/*
function formatRA(ra) {
  if (!ra) return ''
  const trimmed = ra.trim()
  if (/[hms]/i.test(trimmed)) return trimmed

  const numbers = trimmed.match(/\d+(?:\.\d+)?/g)
  if (!numbers) return trimmed

  if (numbers.length === 3) {
    let h = parseInt(numbers[0], 10)
    let m = parseInt(numbers[1], 10)
    let s = parseInt(numbers[2], 10)
    if (h >= 0 && h <= 24 && m >= 0 && m < 60 && s >= 0 && s < 60) {
      return `${h.toString().padStart(2, '0')}h ${m.toString().padStart(2, '0')}m ${s.toString().padStart(2, '0')}s`
    }
  } else if (numbers.length === 2) {
    let h = parseInt(numbers[0], 10)
    let m = parseInt(numbers[1], 10)
    if (h >= 0 && h <= 24 && m >= 0 && m < 60) {
      return `${h.toString().padStart(2, '0')}h ${m.toString().padStart(2, '0')}m`
    }
  } else if (numbers.length === 1) {
    let val = parseFloat(numbers[0])
    if (!isNaN(val) && val >= 0 && val <= 24) {
      let h = Math.floor(val)
      let minutesFloat = (val - h) * 60
      let m = Math.floor(minutesFloat)
      let s = Math.round((minutesFloat - m) * 60)
      if (s === 60) { m++; s = 0 }
      if (m === 60) { h++; m = 0 }
      return `${h.toString().padStart(2, '0')}h ${m.toString().padStart(2, '0')}m ${s.toString().padStart(2, '0')}s`
    }
  }
  return trimmed
}

function formatDec(dec) {
  if (!dec) return ''
  const trimmed = dec.trim()
  if (/[°'"]/i.test(trimmed)) return trimmed

  let sign = ''
  let value = trimmed
  if (value.startsWith('+') || value.startsWith('-')) {
    sign = value[0]
    value = value.slice(1)
  }

  const numbers = value.match(/\d+(?:\.\d+)?/g)
  if (!numbers) return trimmed

  if (numbers.length === 3) {
    let d = parseInt(numbers[0], 10)
    let m = parseInt(numbers[1], 10)
    let s = parseInt(numbers[2], 10)
    if (d >= 0 && d <= 90 && m >= 0 && m < 60 && s >= 0 && s < 60) {
      return `${sign}${d.toString().padStart(2, '0')}° ${m.toString().padStart(2, '0')}' ${s.toString().padStart(2, '0')}"`
    }
  } else if (numbers.length === 2) {
    let d = parseInt(numbers[0], 10)
    let m = parseInt(numbers[1], 10)
    if (d >= 0 && d <= 90 && m >= 0 && m < 60) {
      return `${sign}${d.toString().padStart(2, '0')}° ${m.toString().padStart(2, '0')}'`
    }
  } else if (numbers.length === 1) {
    let val = parseFloat(numbers[0])
    if (!isNaN(val) && val >= 0 && val <= 90) {
      let d = Math.floor(val)
      let minutesFloat = (val - d) * 60
      let m = Math.floor(minutesFloat)
      let s = Math.round((minutesFloat - m) * 60)
      if (s === 60) { m++; s = 0 }
      if (m === 60) { d++; m = 0 }
      return `${sign}${d.toString().padStart(2, '0')}° ${m.toString().padStart(2, '0')}' ${s.toString().padStart(2, '0')}"`
    }
  }
  return trimmed
}
*/


// Подсчёт суммарных кадров и выдержки из массива экспозиций
/*
function getTotalExposures(exposures) {
  if (!exposures || !exposures.length) return { totalFrames: 0, totalDuration: 0 }
  const totalFrames = exposures.reduce((sum, e) => sum + (e.frame_count || 0), 0)
  const totalDuration = exposures.reduce((sum, e) => sum + (e.frame_count || 0) * (e.exposure || 0), 0)
  return { totalFrames, totalDuration }
}

*/

// ==========================================

/*
function formatDate(dateStr) {
  if (!dateStr) return ''
  return dateStr.replace('T', ' ').slice(0, 19)
}
function formatDateShort(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString()
}
*/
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

function openForm(sess = null) {
  selected.value = sess ? { ...sess } : null
  showForm.value = true
}
/*
function handleCardClick(sess, event) {
  const target = event.target
  if (target.closest('.v-btn') || target.closest('.preview-container') || target.closest('.v-menu')) {
    return
  }
  router.push(`/sessions/${sess.id}`)
}*/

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
    if (selected.value) {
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
</script>

<style scoped>
.session-card-column {
  display: flex;
}

.session-card-column :deep(.session-card) {
  width: 100%;
}
</style>
