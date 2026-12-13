<!--ASTROLoger\frontend\src\components\ColorPickerSwatch.vue-->

<template>
  <div class="color-picker-swatch">
    <v-color-picker
      :model-value="modelValue"
      @update:model-value="$emit('update:modelValue', $event)"
      mode="hexa"
      show-swatches
    ></v-color-picker>
  </div>
</template>

<script setup>
defineProps({
  modelValue: {
    type: String,
    default: '#FFFFFF'
  }
})
defineEmits(['update:modelValue'])
</script>

<style scoped>
/* Скрываем всё, кроме панели swatches */
.color-picker-swatch :deep(.v-color-picker__canvas) {
  display: none !important;
}
.color-picker-swatch :deep(.v-color-picker__controls) {
  display: none !important;
}
.color-picker-swatch :deep(.v-color-picker__edit) {
  display: none !important;
}
.color-picker-swatch :deep(.v-color-picker__preview) {
  display: none !important;
}
.color-picker-swatch :deep(.v-color-picker__swatches) {
  display: flex !important;
  flex-wrap: wrap !important;
  gap: 8px !important;
  overflow: visible !important;
  margin: 0 !important;
  padding: 0 !important;
}
.color-picker-swatch :deep(.v-color-picker__swatch) {
  flex: 0 0 calc(20% - 8px) !important;
  margin: 0 !important;
  width: auto !important;
  height: 32px !important;
  border-radius: 4px !important;
  cursor: pointer !important;
}
</style>