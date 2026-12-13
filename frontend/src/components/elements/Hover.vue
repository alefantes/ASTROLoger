<template>
  <span
    ref="rootElement"
    class="hover"
    :class="{ 'hover--block': block }"
    @mouseenter="open"
    @mouseleave="close"
    @focusin="open"
    @focusout="close"
  >
    <span class="hover__activator">
      <slot />
    </span>

    <Teleport to="body">
      <Transition name="hover-panel">
        <span
          v-if="isOpen"
          ref="panelElement"
          class="hover__panel"
          :class="panelClasses"
          :style="panelStyle"
          role="tooltip"
        >
          <slot name="content">
            {{ text }}
          </slot>
        </span>
      </Transition>
    </Teleport>
  </span>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref } from 'vue'

const props = defineProps({
  text: {
    type: String,
    default: ''
  },
  location: {
    type: String,
    default: 'bottom',
    validator: (value) => ['top', 'bottom'].includes(value)
  },
  align: {
    type: String,
    default: 'start',
    validator: (value) => ['start', 'center', 'end'].includes(value)
  },
  maxWidth: {
    type: String,
    default: '520px'
  },
  block: {
    type: Boolean,
    default: false
  }
})

const isOpen = ref(false)
const isPositioned = ref(false)
const rootElement = ref(null)
const panelElement = ref(null)
const panelTop = ref(0)
const panelLeft = ref(0)

const viewportGap = 12
const panelOffset = 10

const panelClasses = computed(() => [
  `hover__panel--${props.location}`
])

const panelStyle = computed(() => ({
  top: `${panelTop.value}px`,
  left: `${panelLeft.value}px`,
  visibility: isPositioned.value ? 'visible' : 'hidden'
}))

const clamp = (value, min, max) => Math.min(Math.max(value, min), max)

const addWindowListeners = () => {
  window.addEventListener('resize', updatePosition)
  window.addEventListener('scroll', updatePosition, true)
}

const removeWindowListeners = () => {
  window.removeEventListener('resize', updatePosition)
  window.removeEventListener('scroll', updatePosition, true)
}

const updatePosition = () => {
  const root = rootElement.value
  const panel = panelElement.value
  if (!root || !panel) {
    return
  }

  const rootRect = root.getBoundingClientRect()
  const panelRect = panel.getBoundingClientRect()
  const availableRight = window.innerWidth - viewportGap
  const availableBottom = window.innerHeight - viewportGap
  const maxLeft = Math.max(viewportGap, availableRight - panelRect.width)

  let nextLeft = rootRect.left
  if (props.align === 'center') {
    nextLeft = rootRect.left + (rootRect.width - panelRect.width) / 2
  } else if (props.align === 'end') {
    nextLeft = rootRect.right - panelRect.width
  }

  let nextTop = props.location === 'top'
    ? rootRect.top - panelRect.height - panelOffset
    : rootRect.bottom + panelOffset

  if (props.location === 'bottom' && nextTop + panelRect.height > availableBottom) {
    nextTop = rootRect.top - panelRect.height - panelOffset
  } else if (props.location === 'top' && nextTop < viewportGap) {
    nextTop = rootRect.bottom + panelOffset
  }

  panelLeft.value = clamp(nextLeft, viewportGap, maxLeft)
  panelTop.value = Math.max(viewportGap, nextTop)
  isPositioned.value = true
}

const open = async () => {
  if (isOpen.value) {
    updatePosition()
    return
  }

  isOpen.value = true
  isPositioned.value = false
  addWindowListeners()
  await nextTick()
  updatePosition()
}

const close = () => {
  isOpen.value = false
  isPositioned.value = false
  removeWindowListeners()
}

onBeforeUnmount(removeWindowListeners)
</script>

<style scoped>
.hover {
  position: relative;
  display: inline-flex;
  min-width: 0;
}

.hover--block {
  display: flex;
  width: 100%;
}

.hover__activator {
  display: inline-flex;
  min-width: 0;
}

.hover--block .hover__activator {
  display: flex;
  width: 100%;
}

.hover--block .hover__activator > :deep(*) {
  width: 100%;
}

.hover__panel {
  position: fixed;
  z-index: 4000;
  width: max-content;
  max-width: min(v-bind(maxWidth), calc(100vw - 24px));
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

.hover-panel-enter-active,
.hover-panel-leave-active {
  transition: opacity 120ms ease, transform 120ms ease;
}

.hover-panel-enter-from,
.hover-panel-leave-to {
  opacity: 0;
}

.hover-panel-enter-from.hover__panel--bottom,
.hover-panel-leave-to.hover__panel--bottom {
  transform: translateY(-4px);
}

.hover-panel-enter-from.hover__panel--top,
.hover-panel-leave-to.hover__panel--top {
  transform: translateY(4px);
}
</style>
