<!-- ASTROLoger/frontend/src/plugins/PluginMount.vue -->

<template>
  <div v-if="plugins.length">
    <div
      v-for="plugin in plugins"
      :key="plugin.id"
      class="plugin-mount-item"
    >
      <slot name="before" :plugin="plugin" />

      <component
        v-if="plugin.component"
        :is="plugin.component"
        :context="context"
        :plugin="plugin"
      />

      <div v-else-if="showMissing" class="text-caption text-medium-emphasis">
        Нет интерфейсного компонента для модуля: {{ plugin.label || plugin.displayName }}
      </div>

      <slot name="after" :plugin="plugin" />
    </div>
  </div>
  <slot v-else name="empty" />
</template>

<script setup>
import { computed } from 'vue'
import { getZoneModules } from './pluginManager'

const props = defineProps({
  zone: {
    type: String,
    required: true
  },
  context: {
    type: Object,
    default: () => ({})
  },
  showMissing: {
    type: Boolean,
    default: false
  },
  pluginName: {
    type: String,
    default: ''
  }
})

const plugins = computed(() => {
  const modules = getZoneModules(props.zone)
  return props.pluginName ? modules.filter(plugin => plugin.name === props.pluginName) : modules
})
</script>

<style scoped>
.plugin-mount-item {
  margin-bottom: 8px;
}
</style>
