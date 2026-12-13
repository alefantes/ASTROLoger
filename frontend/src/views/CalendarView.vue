<!--ASTROLoger/frontend/src/views/CalendarView.vue -->
<template>
  <v-container fluid fill-height style="height: calc(100vh - 64px); overflow-y: auto;">
    <v-row>
      <v-col>
        <div class="text-h5 font-weight-medium mb-4">{{ $t('calendar.title') }}</div>
      </v-col>
    </v-row>
    <v-row align="center" justify="center" style="height: calc(100% - 60px);">
      <v-col cols="12" style="height: 100%; display: flex; flex-direction: column;">
        <FullCalendar
          ref="calendarRef"
          :options="calendarOptions"
          style="flex: 1; min-height: 0;"
        >
          <template #eventContent="arg">
            <span class="calendar-event-content">
              <span v-if="arg.timeText" class="calendar-event-time">{{ arg.timeText }}</span>
              <span class="calendar-event-title">{{ arg.event.title }}</span>
            </span>
          </template>
        </FullCalendar>
      </v-col>
    </v-row>
    <v-dialog v-model="showForm" content-class="d-flex align-center justify-center">
      <SessionForm :session="selectedSession" :isEdit="!!selectedSession" @save="saveSession" @close="showForm=false" />
    </v-dialog>
    <Teleport to="body">
      <Transition name="calendar-hint">
        <div
          v-if="calendarHint.visible"
          ref="calendarHintPanelRef"
          class="calendar-event-hint"
          :style="calendarHintStyle"
          role="tooltip"
        >
          {{ calendarHint.text }}
        </div>
      </Transition>
    </Teleport>
  </v-container>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useSessionStore } from '../stores/sessionStore'
import { useEquipmentStore } from '../stores/equipmentStore'
import { useOpticalTrainStore } from '../stores/opticalTrainStore'
import SessionForm from '../components/SessionForm.vue'
import axios from 'axios'
import FullCalendar from '@fullcalendar/vue3'
import dayGridPlugin from '@fullcalendar/daygrid'
import timeGridPlugin from '@fullcalendar/timegrid'
import interactionPlugin from '@fullcalendar/interaction'
import ruLocale from '@fullcalendar/core/locales/ru'

const router = useRouter()
const { t, locale } = useI18n()
const sessionStore = useSessionStore()
const equipmentStore = useEquipmentStore()
const trainStore = useOpticalTrainStore()

const showForm = ref(false)
const selectedSession = ref(null)
const calendarRef = ref(null)
const calendarHintPanelRef = ref(null)

const calendarEvents = ref([])
const calendarHint = ref({
  visible: false,
  text: '',
  top: 0,
  left: 0,
  positioned: false
})

let clickTimer = null
let lastClickId = null
let calendarHintElement = null

const calendarHintStyle = computed(() => ({
  top: `${calendarHint.value.top}px`,
  left: `${calendarHint.value.left}px`,
  visibility: calendarHint.value.positioned ? 'visible' : 'hidden'
}))

watch(() => sessionStore.items, (sessions) => {
  calendarEvents.value = sessions.map(session => ({
    id: session.id,
    title: session.title,
    start: session.start_time || session.created_at,
    end: session.end_time || undefined,
    extendedProps: {
      session: session
    }
  }))
  if (calendarRef.value) {
    const calendarApi = calendarRef.value.getApi()
    calendarApi.removeAllEvents()
    calendarApi.addEventSource(calendarEvents.value)
  }
}, { immediate: true, deep: true })

function handleEventClick(info) {
  const session = info.event.extendedProps.session
  if (!session) return

  const sessionId = session.id

  if (lastClickId === sessionId && clickTimer) {
    clearTimeout(clickTimer)
    clickTimer = null
    lastClickId = null
    selectedSession.value = { ...session }
    showForm.value = true
    return
  }

  lastClickId = sessionId
  if (clickTimer) clearTimeout(clickTimer)
  clickTimer = setTimeout(() => {
    router.push(`/sessions/${sessionId}`)
    lastClickId = null
    clickTimer = null
  }, 250)
}

function formatSessionCoordinates(session) {
  const latitude = Number(session?.latitude)
  const longitude = Number(session?.longitude)
  if (Number.isFinite(latitude) && Number.isFinite(longitude)) {
    return `${latitude.toFixed(4)}, ${longitude.toFixed(4)}`
  }
  return '—'
}

function getEventHintText(session) {
  const objectLabel = session?.object_name?.trim()
    ? session.object_name.trim()
    : formatSessionCoordinates(session)

  return [
    objectLabel,
    '',
    t('calendar.singleClickView'),
    t('calendar.doubleClickEdit')
  ].join('\n')
}

function addCalendarHintListeners() {
  window.addEventListener('resize', updateCalendarHintPosition)
  window.addEventListener('scroll', updateCalendarHintPosition, true)
}

function removeCalendarHintListeners() {
  window.removeEventListener('resize', updateCalendarHintPosition)
  window.removeEventListener('scroll', updateCalendarHintPosition, true)
}

function updateCalendarHintPosition() {
  const eventElement = calendarHintElement
  const panel = calendarHintPanelRef.value
  if (!eventElement || !panel) return

  const viewportGap = 12
  const panelOffset = 10
  const eventRect = eventElement.getBoundingClientRect()
  const panelRect = panel.getBoundingClientRect()
  const availableRight = window.innerWidth - viewportGap
  const availableBottom = window.innerHeight - viewportGap
  const maxLeft = Math.max(viewportGap, availableRight - panelRect.width)

  let nextLeft = eventRect.left + (eventRect.width - panelRect.width) / 2
  let nextTop = eventRect.bottom + panelOffset

  if (nextTop + panelRect.height > availableBottom) {
    nextTop = eventRect.top - panelRect.height - panelOffset
  }

  calendarHint.value = {
    ...calendarHint.value,
    left: Math.min(Math.max(nextLeft, viewportGap), maxLeft),
    top: Math.max(viewportGap, nextTop),
    positioned: true
  }
}

async function showEventHint(info) {
  const session = info.event.extendedProps.session
  if (!session) return

  calendarHintElement = info.el
  calendarHint.value = {
    visible: true,
    text: getEventHintText(session),
    top: 0,
    left: 0,
    positioned: false
  }
  addCalendarHintListeners()
  await nextTick()
  updateCalendarHintPosition()
}

function hideEventHint() {
  calendarHint.value = {
    ...calendarHint.value,
    visible: false,
    positioned: false
  }
  calendarHintElement = null
  removeCalendarHintListeners()
}

const calendarOptions = computed(() => ({
  plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin],
  locales: [ruLocale],
  initialView: 'dayGridMonth',
  headerToolbar: {
    left: 'prev,next today',
    center: 'title',
    right: 'dayGridYear,dayGridMonth,timeGridWeek,timeGridDay'
  },
  events: calendarEvents.value,
  eventClick: handleEventClick,
  eventMouseEnter: showEventHint,
  eventMouseLeave: hideEventHint,
  editable: false,
  selectable: true,
  locale: locale.value,
  firstDay: 1,
  buttonText: {
    today: t('calendar.today'),
    month: t('calendar.month'),
    week: t('calendar.week'),
    day: t('calendar.day'),
    year: t('calendar.year')
  },
  height: 'auto',
  contentHeight: 'auto',
  aspectRatio: 2,
  viewHeight: 'auto'
}))

async function saveSession(sessionData, files) {
  let savedSession
  if (selectedSession.value) {
    savedSession = await sessionStore.updateSession(selectedSession.value.id, sessionData)
  } else {
    savedSession = await sessionStore.addSession(sessionData)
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
      } catch (err) { console.error(err) }
    }
    await sessionStore.fetchSessions()
  }
  showForm.value = false
  selectedSession.value = null
}

onMounted(async () => {
  await equipmentStore.fetchEquipment()
  await trainStore.fetchTrains()
  await sessionStore.fetchSessions()
})

onBeforeUnmount(() => {
  if (clickTimer) clearTimeout(clickTimer)
  removeCalendarHintListeners()
})
</script>

<style scoped>
.v-container {
  height: calc(100vh - 64px);
  overflow-y: auto;
}
:deep(.fc-daygrid-day-frame) {
  min-height: 35px;
}
:deep(.fc-daygrid-day-number) {
  font-size: 11px;
}
:deep(.fc .fc-daygrid-body) {
  min-height: auto;
}
:deep(.fc-timegrid-slot) {
  height: 25px;
}
:deep(.fc-timegrid-slot-label) {
  font-size: 10px;
}
.calendar-event-content {
  display: inline-flex;
  align-items: baseline;
  gap: 4px;
  min-width: 0;
  max-width: 100%;
  overflow: hidden;
}
.calendar-event-time {
  flex: 0 0 auto;
}
.calendar-event-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.calendar-event-hint {
  position: fixed;
  z-index: 4000;
  width: max-content;
  max-width: min(560px, calc(100vw - 24px));
  padding: 14px 16px;
  color: rgba(var(--v-theme-on-surface), 0.84);
  border: 1px solid rgba(var(--v-theme-primary), 0.36);
  border-radius: 10px;
  background:
    radial-gradient(circle at 12% 0%, rgba(var(--v-theme-primary), 0.16), transparent 42%),
    rgba(var(--v-theme-surface), 0.96);
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.28);
  white-space: pre-line;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
  font-size: 0.86rem;
  line-height: 1.55;
  pointer-events: none;
}
.calendar-hint-enter-active,
.calendar-hint-leave-active {
  transition: opacity 120ms ease, transform 120ms ease;
}
.calendar-hint-enter-from,
.calendar-hint-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
