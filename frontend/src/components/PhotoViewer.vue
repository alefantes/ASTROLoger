<!--ASTROLoger\frontend\src\components\PhotoViewer.vue-->


<template>
  <v-dialog
    v-model="dialog"
    width="1300"
    max-width="95vw"
    @click:outside="close"
    persistent
    content-class="photo-viewer-dialog"
  >
    <v-card class="photo-viewer-card">
      <v-card-actions class="photo-viewer-actions">
      <v-btn
        icon
        class="photo-viewer-action-btn"
        @click="resetZoom"
        title="Сбросить масштаб"
      >
        <v-icon>mdi-magnify-remove-outline</v-icon>
      </v-btn>
      <v-spacer></v-spacer>
      <Slider
        v-model="scalePercent"
        class="photo-viewer-scale-slider"
        :label="$t('photo_viewer.move_to_scale')"
        :min="50"
        :max="300"
        :step="10"
        thumb-label="always"
        density="compact"
      />
      <v-spacer></v-spacer>
      <v-tooltip v-if="currentPhoto" location="bottom">
        <template #activator="{ props: tooltipProps }">
          <v-btn
            v-bind="tooltipProps"
            icon
            :class="{ 'photo-viewer-map-preview-btn': currentPhoto.use_as_map_preview }"
            :aria-label="$t('photo_viewer.use_as_map_preview')"
            :color="currentPhoto.use_as_map_preview ? 'primary' : undefined"
            :loading="mapPreviewLoading"
            @click="toggleMapPreview"
          >
            <v-icon>{{ mapPreviewIcon }}</v-icon>
          </v-btn>
        </template>
        <span>{{ $t('photo_viewer.use_as_map_preview') }}</span>
      </v-tooltip>
      <v-btn
        icon
        class="photo-viewer-action-btn"
        @click="close"
      >
        <v-icon>mdi-close</v-icon>
      </v-btn>
      </v-card-actions>
      
      <div class="photo-viewer-container">
        <!-- Левая колонка: миниатюры -->
        <div class="thumbnails-column">
          <div 
            v-for="(photo, index) in photos" 
            :key="photo.id"
            class="thumbnail-item"
            :class="{ active: currentIndex === index }"
            @click="selectPhoto(index)"
          >
            <img 
              :src="photo.preview_url" 
              :alt="'Thumbnail ' + (index + 1)"
              class="thumbnail-img"
            />
            <v-icon
              v-if="photo.use_as_map_preview"
              class="thumbnail-map-preview-icon"
              size="18"
              icon="mdi-map-check"
            />
          </div>
        </div>
        
        <!-- Правая колонка: масштабируемое фото -->
        <div
          class="main-photo-column"
          @wheel="onWheel"
          @mousedown="startDrag"
          @mousemove="onDrag"
          @mouseup="stopDrag"
          @mouseleave="stopDrag"
        >
          <div
            class="main-photo-wrapper"
            :class="{ 'is-zoomed': scale > 1, 'is-dragging': isDragging }"
            :style="photoTransformStyle"
          >
            <img 
              :src="currentPhotoUrl" 
              alt="Main photo"
              class="main-photo-img"
              draggable="false"
            />
          </div>
          <div class="photo-counter" v-if="photos.length > 1">
            {{ currentIndex + 1 }} / {{ photos.length }}
          </div>
          <div v-if="scale !== 1" class="zoom-info">Масштаб: {{ Math.round(scale * 100) }}%</div>
        </div>
      </div>
    </v-card>
  </v-dialog>
</template>

<script setup>
import axios from 'axios'
import { ref, computed, watch } from 'vue'
import Slider from './elements/Slider.vue'
import { useThemeStore } from '../stores/themeStore'

const themeStore = useThemeStore()

const props = defineProps({
  modelValue: Boolean,
  photos: {
    type: Array,
    default: () => []
  },
  initialIndex: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits(['update:modelValue', 'map-preview-updated'])

const dialog = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const currentIndex = ref(props.initialIndex)
const scale = ref(1)
const position = ref({ x: 0, y: 0 })
const isDragging = ref(false)
const dragStart = ref({ x: 0, y: 0 })
const mapPreviewLoading = ref(false)

const scalePercent = computed({
  get: () => Math.round(scale.value * 100),
  set: (value) => {
    scale.value = Math.min(300, Math.max(50, Number(value))) / 100

    if (scale.value <= 1) {
      resetPosition()
    }
  }
})

// Сброс масштаба при смене фото или закрытии
function resetZoom() {
  scale.value = 1
  resetPosition()
}

function resetPosition() {
  position.value = { x: 0, y: 0 }
  isDragging.value = false
}

function selectPhoto(index) {
  if (index >= 0 && index < props.photos.length) {
    currentIndex.value = index
    resetZoom() // Сбрасываем масштаб при смене фото
  }
}

function close() {
  dialog.value = false
  resetZoom()
}

function onWheel(event) {
  if (!dialog.value) return
  event.preventDefault()
  const delta = event.deltaY > 0 ? -0.1 : 0.1
  let newScale = scale.value + delta
  newScale = Math.min(3, Math.max(0.5, newScale))
  scale.value = newScale

  if (newScale <= 1) {
    resetPosition()
  }
}

function startDrag(event) {
  if (scale.value <= 1 || event.button !== 0) return

  event.preventDefault()
  isDragging.value = true
  dragStart.value = {
    x: event.clientX - position.value.x,
    y: event.clientY - position.value.y
  }
}

function onDrag(event) {
  if (!isDragging.value) return

  position.value = {
    x: event.clientX - dragStart.value.x,
    y: event.clientY - dragStart.value.y
  }
}

function stopDrag() {
  isDragging.value = false
}

const photoTransformStyle = computed(() => ({
  transform: `translate(${position.value.x}px, ${position.value.y}px) scale(${scale.value})`,
  transition: isDragging.value ? 'none' : 'transform 0.1s ease-out'
}))

const currentPhoto = computed(() => {
  return props.photos[currentIndex.value] || null
})

const mapPreviewIcon = computed(() => {
  return themeStore.activeTheme === 'dark'
    ? 'mdi-map-check'
    : 'mdi-map-check-outline'
})

// Текущее фото для отображения
const currentPhotoUrl = computed(() => {
  const photo = currentPhoto.value
  if (!photo) return ''
  return photo.original_url || photo.preview_url || ''
})

async function toggleMapPreview() {
  if (!currentPhoto.value || mapPreviewLoading.value) return
  mapPreviewLoading.value = true
  try {
    const response = await axios.patch(`/api/v1/photos/${currentPhoto.value.id}/map-preview`)
    emit('map-preview-updated', response.data)
  } catch (error) {
    console.error('Failed to update map preview photo', error)
  } finally {
    mapPreviewLoading.value = false
  }
}

// Сброс индекса и масштаба при закрытии
watch(dialog, (newVal) => {
  if (!newVal) {
    currentIndex.value = props.initialIndex
    resetZoom()
  }
})

// Обновление индекса, если изменился initialIndex
watch(() => props.initialIndex, (newVal) => {
  currentIndex.value = newVal
  resetZoom()
})
</script>

<style scoped>
.photo-viewer-scale-slider {
  position: relative;
  top: 16px;
}

.photo-viewer-map-preview-btn {
  color: #fff;
  background: rgb(var(--v-theme-primary));
  border: 1px solid rgba(255, 255, 255, 0.24);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.34);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
}

.photo-viewer-container {
  display: flex;
  gap: 16px;
  padding: 16px;
  min-height: 80vh;
}

.thumbnails-column {
  width: 120px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  overflow-y: auto;
  max-height: 70vh;
  padding-right: 8px;
}

.thumbnail-item {
  position: relative;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.2s ease;
}

.thumbnail-item:hover {
  transform: scale(1.02);
}

.thumbnail-img {
  width: 100%;
  height: 80px;
  object-fit: cover;
  border-radius: 7px;
  display: block;
}

.thumbnail-map-preview-icon {
  position: absolute;
  right: 6px;
  top: 6px;
  color: #ffffff;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.7));
}

.main-photo-column {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  border-radius: 10px;
}

.main-photo-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  min-height: 60vh;
  transition: transform 0.1s ease-out;
  cursor: default;
  will-change: transform;
}

.main-photo-wrapper.is-zoomed {
  cursor: grab;
}

.main-photo-wrapper.is-dragging {
  cursor: grabbing;
}

.main-photo-img {
  max-width: 100%;
  max-height: 70vh;
  object-fit: contain;
  border-radius: 8px;
  user-select: none;
  pointer-events: none;
}

.photo-counter {
  margin-top: 12px;
  font-size: 14px;
  text-align: center;
}

.zoom-info {
  position: absolute;
  bottom: 16px;
  left: 16px;
  padding: 5px 10px;
  border-radius: 999px;
  font-size: 12px;
  pointer-events: none;
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
}

.thumbnails-column::-webkit-scrollbar {
  width: 6px;
}

.thumbnails-column::-webkit-scrollbar-track,
.thumbnails-column::-webkit-scrollbar-thumb {
  border-radius: 3px;
}
</style>
