<template>
  <v-slider
    class="astro-slider"
    :model-value="modelValue"
    v-bind="$attrs"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <template v-for="(_, slotName) in $slots" #[slotName]="slotProps">
      <slot :name="slotName" v-bind="slotProps || {}" />
    </template>
  </v-slider>
</template>

<script setup>
defineOptions({
  inheritAttrs: false
})

defineProps({
  modelValue: {
    type: [Number, String],
    required: true
  }
})

const emit = defineEmits(['update:modelValue'])
</script>

<style scoped>
.astro-slider {
  --astro-slider-track: rgba(65, 83, 123, 0.16);
  --astro-slider-thumb-ring: rgba(74, 116, 223, 0.14);
}

:global(.v-theme--dark) .astro-slider {
  --astro-slider-track: rgba(212, 220, 241, 0.16);
  --astro-slider-thumb-ring: rgba(93, 125, 240, 0.14);
}

.astro-slider :deep(.v-slider-track__background) {
  background: var(--astro-slider-track) !important;
}

.astro-slider :deep(.v-slider-track__fill),
.astro-slider :deep(.v-slider-thumb__surface),
.astro-slider :deep(.v-slider-thumb__label) {
  background: var(--astro-primary) !important;
}

.astro-slider :deep(.v-slider-thumb__surface) {
  box-shadow: 0 0 0 5px var(--astro-slider-thumb-ring) !important;
}

.astro-slider :deep(.v-slider-thumb__label) {
  color: #ffffff !important;
}
</style>
