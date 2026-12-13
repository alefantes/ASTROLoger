<template>
  <Select
    :input-component="VAutocomplete"
    :model-value="modelValue"
    v-bind="$attrs"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <template v-for="(_, slotName) in $slots" #[slotName]="slotProps">
      <slot :name="slotName" v-bind="slotProps || {}" />
    </template>
  </Select>
</template>

<script setup>
import { VAutocomplete } from 'vuetify/components'
import Select from './Select.vue'

defineOptions({
  inheritAttrs: false
})

defineProps({
  modelValue: {
    type: [String, Number, Object, Array, Boolean],
    default: null
  }
})

const emit = defineEmits(['update:modelValue'])
</script>
