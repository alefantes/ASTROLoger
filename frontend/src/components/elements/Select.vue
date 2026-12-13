<template>
  <div
    ref="selectRoot"
    :class="['astro-select-root', themeClass]"
  >
    <component
      :is="inputComponent"
      class="astro-select"
      :model-value="modelValue"
      :menu-props="resolvedMenuProps"
      v-bind="$attrs"
      @update:model-value="emit('update:modelValue', $event)"
    >
      <template v-for="(_, slotName) in $slots" #[slotName]="slotProps">
        <slot :name="slotName" v-bind="slotProps || {}" />
      </template>
    </component>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useTheme } from 'vuetify'
import { VSelect } from 'vuetify/components'

defineOptions({
  inheritAttrs: false
})

const props = defineProps({
  inputComponent: {
    type: Object,
    default: () => VSelect
  },
  modelValue: {
    type: [String, Number, Object, Array, Boolean],
    default: null
  },
  menuProps: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:modelValue'])
const theme = useTheme()
const selectRoot = ref(null)

const themeClass = computed(() => (
  theme.global.current.value.dark ? 'astro-select-root--dark' : 'astro-select-root--light'
))

const resolvedMenuProps = computed(() => ({
  ...props.menuProps,
  attach: props.menuProps.attach ?? selectRoot.value,
  contentClass: [props.menuProps.contentClass, 'astro-select-menu'].filter(Boolean).join(' ')
}))
</script>

<style scoped>
.astro-select-root {
  width: 100%;
}

.astro-select-root--dark :deep(.v-label) {
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.astro-select-root--dark :deep(.v-field) {
  color: var(--astro-text) !important;
  background: rgba(212, 220, 241, 0.055) !important;
  border-radius: 10px !important;
}

.astro-select-root--dark :deep(.v-field--variant-filled .v-field__outline::before),
.astro-select-root--dark :deep(.v-field--variant-filled .v-field__outline::after) {
  border: 0 !important;
  transform: none !important;
}

.astro-select-root--dark :deep(.v-field__outline) {
  color: rgba(190, 202, 232, 0.20) !important;
}

.astro-select-root--dark :deep(.v-field:hover .v-field__outline) {
  color: rgba(190, 202, 232, 0.34) !important;
}

.astro-select-root--dark :deep(.v-field--focused .v-field__outline) {
  color: var(--astro-primary) !important;
}

.astro-select-root--dark :deep(.v-field__input),
.astro-select-root--dark :deep(.v-select__selection) {
  color: var(--astro-text) !important;
}

.astro-select-root--dark :deep(.v-input__details),
.astro-select-root--dark :deep(.v-messages) {
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.astro-select-root--dark :deep(.v-input--error .v-messages),
.astro-select-root--dark :deep(.v-input--error .v-field__outline) {
  color: var(--astro-delete) !important;
}

.astro-select-root--dark :deep(.v-input .v-icon) {
  color: var(--astro-icon) !important;
}

.astro-select-root--dark :deep(.astro-select-menu .v-list) {
  padding: 6px !important;
  color: var(--astro-text) !important;
  background:
    radial-gradient(circle at 10% 0%, rgba(93, 125, 240, 0.12), transparent 42%),
    linear-gradient(135deg, rgba(39, 48, 68, 0.99), rgba(25, 32, 47, 0.99)) !important;
  border: 1px solid var(--astro-card-border) !important;
  border-radius: 10px !important;
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.34) !important;
}

.astro-select-root--dark :deep(.astro-select-menu .v-list-item) {
  min-height: 46px;
  color: var(--astro-text) !important;
  border-radius: 8px !important;
}

.astro-select-root--dark :deep(.astro-select-menu .v-list-item__overlay) {
  opacity: 0 !important;
}

.astro-select-root--dark :deep(.astro-select-menu .v-list-item:hover) {
  background: rgba(212, 220, 241, 0.09) !important;
}

.astro-select-root--dark :deep(.astro-select-menu .v-list-item--active) {
  color: #ffffff !important;
  background: rgba(93, 125, 240, 0.24) !important;
}

.astro-select-root--light :deep(.v-label) {
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.astro-select-root--light :deep(.v-field) {
  color: var(--astro-text) !important;
  background: rgba(65, 83, 123, 0.055) !important;
  border-radius: 10px !important;
}

.astro-select-root--light :deep(.v-field--variant-filled .v-field__outline::before),
.astro-select-root--light :deep(.v-field--variant-filled .v-field__outline::after) {
  border: 0 !important;
  transform: none !important;
}

.astro-select-root--light :deep(.v-field__outline) {
  color: rgba(106, 121, 151, 0.24) !important;
}

.astro-select-root--light :deep(.v-field:hover .v-field__outline) {
  color: rgba(74, 116, 223, 0.40) !important;
}

.astro-select-root--light :deep(.v-field--focused .v-field__outline) {
  color: var(--astro-primary) !important;
}

.astro-select-root--light :deep(.v-field__input),
.astro-select-root--light :deep(.v-select__selection) {
  color: var(--astro-text) !important;
}

.astro-select-root--light :deep(.v-input__details),
.astro-select-root--light :deep(.v-messages) {
  color: var(--astro-muted) !important;
  opacity: 1 !important;
}

.astro-select-root--light :deep(.v-input--error .v-messages),
.astro-select-root--light :deep(.v-input--error .v-field__outline) {
  color: var(--astro-delete) !important;
}

.astro-select-root--light :deep(.v-input .v-icon) {
  color: var(--astro-icon) !important;
}

.astro-select-root--light :deep(.astro-select-menu .v-list) {
  padding: 6px !important;
  color: var(--astro-text) !important;
  background:
    radial-gradient(circle at 10% 0%, rgba(202, 226, 255, 0.42), transparent 44%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.99), rgba(244, 247, 252, 0.99)) !important;
  border: 1px solid rgba(132, 143, 160, 0.22) !important;
  border-radius: 10px !important;
  box-shadow: 0 18px 42px rgba(35, 42, 58, 0.18) !important;
}

.astro-select-root--light :deep(.astro-select-menu .v-list-item) {
  min-height: 46px;
  color: var(--astro-text) !important;
  border-radius: 8px !important;
}

.astro-select-root--light :deep(.astro-select-menu .v-list-item__overlay) {
  opacity: 0 !important;
}

.astro-select-root--light :deep(.astro-select-menu .v-list-item:hover) {
  background: rgba(65, 83, 123, 0.07) !important;
}

.astro-select-root--light :deep(.astro-select-menu .v-list-item--active) {
  color: var(--astro-primary-dark) !important;
  background: rgba(74, 116, 223, 0.13) !important;
}
</style>
