<!-- src/components/SessionCard.vue -->

<template>
  <v-card
    class="session-card"
    :class="{ 'session-card--notes-expanded': expanded }"
    style="height: 100%; display: flex; flex-direction: column;"
  >
    <div
      class="card-click-area"
      style="flex: 1;"
      @click="emit('card-click', session, $event)"
    >
      <v-row no-gutters>
        <v-col cols="8" class="pa-3">
          <template v-if="session.title && session.title.length > 30">
            <v-tooltip location="top">
              <template #activator="{ props }">
                <v-card-title class="pa-0 mb-2" v-bind="props">
                  {{ session.title }}
                </v-card-title>
              </template>
              <span>{{ session.title }}</span>
            </v-tooltip>
          </template>
          <v-card-title v-else class="pa-0 mb-2">
            {{ session.title }}
          </v-card-title>
          <v-card-subtitle class="pa-0 mb-2">
            {{ formatDate(session.start_time) }}
            <span v-if="session.end_time">
              — {{ formatDate(session.end_time) }}
            </span>
          </v-card-subtitle>
          <div class="text-body-2 mb-1">
            <div>
              <strong>{{ t('session.objectName') }}:</strong>
              {{ session.object_name || '-' }}
            </div>
            <div>
              <strong>{{ t('session.location') }}:</strong>
              {{ session.location_name }}
              {{ session.latitude ?? '-' }}
              /
              {{ session.longitude ?? '-' }}
            </div>
            <div v-if="session.ra && session.dec">
              <strong>{{ t('session.ra') }}, {{ t('session.dec') }}:</strong>
              <br>
              {{ formatRA(session.ra) }}
              /
              {{ formatDec(session.dec) }}
            </div>
            <div>
              <strong>{{ t('session.equipment') }}:</strong>
              <span
                v-if="session.train?.equipment?.length"
              >
                <br>
                {{ t('session.trainEquipment') }}:
                {{ session.train.equipment.map(e => e.name).join(', ') }}
              </span>
              <span v-if="session.equipment?.length">
                <br>
                {{ t('session.additionalEquipment') }}:
                {{ session.equipment.map(e => e.name).join(', ') }}
              </span>
              <span
                v-if="!session.train?.equipment?.length && !session.equipment?.length"
              >
                -
              </span>
            </div>
            <div>
              <strong>{{ t('session.weather') }}:</strong>
              <span
                v-if="session.weather_temp !== null && session.weather_temp !== undefined"
              >
                {{ session.weather_temp }}°C
              </span>
              <span v-else>-</span>
              <span v-if="session.weather_clouds">
                , {{ t(`weather.${session.weather_clouds}`) }}
              </span>
            </div>
            <div>
              <strong>{{ t('session.seeing') }}:</strong>
              {{ session.seeing ? t(`seeing.${session.seeing}`) : '-' }}
            </div>
            <div v-if="session.exposures?.length">

              <strong>{{ t('session.framesExposure') }}:</strong>

              {{ getTotalExposures(session.exposures).totalFrames }}

              /

              {{ getTotalExposures(session.exposures).totalDuration }} {{ t('session.secondsShort') }}

            </div>
            <div
              v-else-if="session.frame_count !== null || session.exposure !== null"
            >
              <strong>{{ t('session.framesExposure') }}:</strong>
              {{ session.frame_count ?? '-' }}
              /
              {{ session.exposure !== null ? session.exposure + 's' : '-' }}
            </div>
            <!--div v-if="session.notes" class="mt-2">
              <strong>{{ t('session.notes') }}:</strong>
              <div
                :class="[
                  'notes-content',
                  { collapsed: !expanded }
                ]"
              >
                <div v-html="renderHtml(session.notes)"></div>
              </div>
              <v-btn
                v-if="isNotesLong(session.notes)"
                variant="text"
                density="compact"
                size="small"
                class="text-caption mt-1"
                @click.stop="expanded = !expanded"
              >
                {{ expanded ? t('common.less') : t('common.more') }}
              </v-btn>
            </div-->
          </div>
        </v-col>
        <!--v-col cols="4" class="pa-2">
          <div
            v-if="session.photos?.length"
            class="preview-container"
            @click.stop="emit('open-photo', session.photos, 0)"
          >
            <v-img
              :src="session.photos[0].preview_url || '/placeholder.png'"
              height="120"
              cover
              class="rounded"
            />
            <div class="text-caption text-center mt-1">
              {{ t('session.clickToZoom') }}
            </div>
          </div>
          <div
            v-else
            class="d-flex justify-center align-center"
            style="height:120px;"
          >
            <v-icon size="48" color="grey-lighten-1">
              mdi-image-off
            </v-icon>
          </div>
        </v-col-->

        <v-col cols="4" class="pa-2">
          <div
            v-if="session.photos?.length"
            class="preview-container"
            @click.stop="emit('open-photo', session.photos, 0)"
          >
            <div
              class="photo-stack"
              :class="{ 'has-multiple': session.photos.length > 1 }"
            >
<div
  v-if="session.photos.length > 1"
  class="secondary-photo"
></div>

<v-img
  :src="session.photos[0].preview_url || session.photos[0].url || '/placeholder.png'"
  height="120"
  cover
  class="rounded primary-photo"
/>
            </div>

            <div class="text-caption text-center mt-2">
              {{ t('session.clickToZoom') }}
            </div>

            <div
              v-if="session.photos.length > 1"
              class="photo-count-badge"
            >
              <v-icon size="16">mdi-layers-triple-outline</v-icon>
              {{ session.photos.length }} {{ t('session.photosShort') }}
            </div>
          </div>

          <div
            v-else
            class="d-flex justify-center align-center"
            style="height:120px;"
          >
            <v-icon size="48" color="grey-lighten-1">
              mdi-image-off
            </v-icon>
          </div>
        </v-col>

        <v-col
          v-if="session.notes"
          cols="12"
          class="px-3 pt-0 pb-2"
        >
          <div class="session-card-notes">
            <div
              v-if="expanded"
              class="notes-content"
            >
              <div class="session-notes-header">
                <strong>{{ t('session.notes') }}:</strong>
                <v-btn
                  variant="outlined"
                  size="small"
                  class="session-notes-toggle"
                  @click.stop="setNotesExpanded(false)"
                >
                  {{ t('common.less') }}
                </v-btn>
              </div>
              <div v-html="renderHtml(session.notes)"></div>
            </div>

            <v-btn
              variant="outlined"
              size="small"
              class="session-notes-toggle mt-2"
              @click.stop="setNotesExpanded(!expanded)"
            >
              {{ expanded ? t('common.less') : t('common.more') }}
            </v-btn>
          </div>
        </v-col> 


      </v-row>
    </div>
    <v-card-actions class="pt-0" @click.stop>
      <v-btn
        :color="session.is_favorite ? 'yellow-darken-4' : ''"
        icon
        variant="text"
        @click.stop="emit('favorite', session.id)"
      >
        <v-icon>
          {{ session.is_favorite ? 'mdi-star' : 'mdi-star-outline' }}
        </v-icon>
      </v-btn>

      <v-btn
        v-if="showCopyButton"
        icon
        variant="text"
        @click.stop="emit('copy', session)"
      >
        <v-icon>mdi-content-duplicate</v-icon>
      </v-btn>
      <v-btn
        icon
        @click.stop="emit('edit', session)"
      >
        <v-icon>mdi-pencil</v-icon>
      </v-btn>
      <v-btn
        v-if="showDeleteButton"
        color="error"
        icon
        @click.stop="emit('delete', session.id)"
      >
        <v-icon>mdi-delete</v-icon>
      </v-btn>
      <v-spacer />
      <span class="text-caption text-grey">
        {{ formatDateShort(session.created_at) }}
      </span>
    </v-card-actions>
  </v-card>
</template>

<script setup>

import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import DOMPurify from 'dompurify'
const { t } = useI18n()
/*const props = defineProps({
  session: {
    type: Object,
    required: true
  }
})*/

const props = defineProps({
  session: {
    type: Object,
    required: true
  },
  showCopyButton: {
    type: Boolean,
    default: true
  },
  showDeleteButton: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits([
  'card-click',
  'favorite',
  'edit',
  'delete',
  'copy',
  'open-photo',
  'notes-expanded'
])

const expanded = ref(false)
const NOTES_CHAR_LIMIT = 200

function formatDate(dateStr) {
  if (!dateStr) return ''
  return dateStr.replace('T', ' ').slice(0, 19)
}

function formatDateShort(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString()
}

function stripHtml(html) {
  const div = document.createElement('div')
  div.innerHTML = html
  return div.textContent || ''
}

function countLines(html) {
  let text = html
    .replace(/<p[^>]*>/gi, '\n')
    .replace(/<\/p>/gi, '\n')
    .replace(/<div[^>]*>/gi, '\n')
    .replace(/<\/div>/gi, '\n')
    .replace(/<br[^>]*>/gi, '\n')
    .replace(/<li[^>]*>/gi, '\n• ')
  text = text.replace(/<[^>]+>/g, '')
  //return text.split('\n').length
  return text.split('\n').filter(line => line.trim()).length
}

function isNotesLong(html) {
  return (
    stripHtml(html).length > NOTES_CHAR_LIMIT ||
    countLines(html) > 3
  )
}

function renderHtml(html) {
  return DOMPurify.sanitize(html)
}

function setNotesExpanded(value) {
  expanded.value = value
  emit('notes-expanded', props.session.id, value)
}

function getTotalExposures(exposures) {
  const totalFrames =
    exposures.reduce((sum, e) => sum + (e.frame_count || 0), 0)
  const totalDuration =
    exposures.reduce(
      (sum, e) => sum + (e.frame_count || 0) * (e.exposure || 0),
      0
    )
  return {
    totalFrames,
    totalDuration
  }
}
// ========== ФОРМАТИРОВАНИЕ RA/DEC ==========
function formatRA(ra) {
  //if (!ra) return ''
  if (ra === null || ra === undefined || ra === '') return ''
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
  //if (!dec) return ''
  if (dec === null || dec === undefined || dec === '') return ''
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
</script>

<style scoped>

.preview-container {
  cursor: pointer;
  transition: transform .2s;
}

.preview-container:hover {
  transform: scale(1.02);
}

.card-click-area {
  cursor: pointer;
}

.notes-content.collapsed {
  max-height: 150px;
  overflow: hidden;
}

.session-card {
  position: relative;
  overflow: hidden;
  transition: box-shadow 0.2s ease;
}

.session-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: var(--hover-color, rgba(255, 200, 150, 0.15));
  opacity: 0;
  transition: opacity 0.2s ease, transform 0.2s ease;
  pointer-events: none;
  z-index: 0;
}

.session-card:hover {
  box-shadow: 0 16px 38px rgba(35, 42, 58, 0.13);
}

.session-card:hover::before {
  opacity: 0;
}

.card-click-area {
  position: relative;
  z-index: 1;
  cursor: default;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}

.notes-content {
  transition: all 0.2s ease;
  padding-left: 0;
}

.notes-content ul,
.notes-content ol {
  padding-left: 1.5rem;
}

.session-card-notes {
  width: 100%;
}

.session-notes-header {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 6px;
}

.session-notes-toggle {
  min-height: 32px;
  padding: 0 12px;
  border-color: rgba(190, 202, 232, 0.42) !important;
  border-radius: 8px;
  color: var(--astro-text, currentColor) !important;
  font-size: 0.9rem;
  font-weight: 500;
  letter-spacing: 0;
  text-transform: none;
  background: rgba(212, 220, 241, 0.045);
}

.session-notes-toggle:hover {
  border-color: rgba(190, 202, 232, 0.68) !important;
  background: rgba(212, 220, 241, 0.09);
}

.notes-content {
  width: 100%;
  box-sizing: border-box;
  transition: all 0.2s ease;
  padding-left: 0;
  padding-right: 0;
}

.notes-content :deep(p) {
  max-width: none !important;
  width: 100% !important;
}

.notes-content :deep(blockquote) {
  border-left: 4px solid currentColor;
  margin: 0.5rem 0;
  padding-left: 1rem;
  opacity: 0.86;
}


.photo-stack {
  position: relative;
  width: 100%;
  height: 120px;
}

.photo-stack.has-multiple {
  width: calc(100% - 18px);
  margin-right: 18px;
  margin-bottom: 18px;
}

.primary-photo {
  position: relative;
  z-index: 2;
  border: 1px solid color-mix(in srgb, var(--astro-card-border) 85%, transparent);
  box-shadow: 0 8px 18px rgba(35, 42, 58, 0.16);
}

.secondary-photo {
  position: absolute;
  top: 12px;
  left: 12px;
  right: -10px;
  height: 120px;
  z-index: 1;
  border-radius: 4px;

  background:
    radial-gradient(
      circle at 18% 20%,
      color-mix(in srgb, var(--astro-primary) 30%, transparent),
      transparent 58%
    ),
    linear-gradient(
      135deg,
      color-mix(in srgb, var(--astro-icon) 24%, transparent),
      color-mix(in srgb, var(--astro-primary-dark) 34%, transparent)
    );

  border: 1px solid color-mix(in srgb, var(--astro-icon) 24%, transparent);
  box-shadow: 0 12px 24px rgba(35, 42, 58, 0.22);
  opacity: 0.95;
}

.photo-count-badge {
  width: max-content;
  margin: 12px auto 0;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 999px;

  background: color-mix(in srgb, var(--astro-icon) 10%, transparent);
  color: var(--astro-icon);
  border: 1px solid color-mix(in srgb, var(--astro-icon) 12%, transparent);

  font-size: 13px;
  line-height: 1;
}

.photo-count-badge .v-icon {
  color: var(--astro-icon);
}

</style>
