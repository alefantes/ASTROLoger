<template>
  <v-dialog
    :model-value="modelValue"
    :width="width"
    :max-width="maxWidth"
    :fullscreen="fullscreen"
    :persistent="persistent"
    :scrollable="scrollable"
    :retain-focus="retainFocus"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <v-card class="dialog-window">
      <header v-if="$slots.title || title" class="dialog-window__header">
        <slot name="title">
          <h2 class="dialog-window__title">{{ title }}</h2>
        </slot>
        <slot name="header-actions" />
      </header>

      <div class="dialog-window__content">
        <slot />
      </div>

      <footer v-if="$slots.actions" class="dialog-window__footer">
        <slot name="actions" />
      </footer>
    </v-card>
  </v-dialog>
</template>

<script setup>
defineProps({
  modelValue: { type: Boolean, required: true },
  title: { type: String, default: '' },
  width: { type: [Number, String], default: 640 },
  maxWidth: { type: [Number, String], default: 'calc(100vw - 32px)' },
  fullscreen: { type: Boolean, default: false },
  persistent: { type: Boolean, default: false },
  scrollable: { type: Boolean, default: false },
  retainFocus: { type: Boolean, default: true }
})

const emit = defineEmits(['update:modelValue'])
</script>

<style scoped>
.dialog-window {
  display: flex;
  max-height: min(90vh, 100%);
  flex-direction: column;
  overflow: hidden;
  color: var(--astro-text) !important;
  border: 1px solid var(--astro-card-border) !important;
  border-radius: 14px !important;
  background: var(--dialog-window-bg) !important;
  box-shadow: var(--dialog-window-shadow) !important;
  backdrop-filter: blur(22px);
  -webkit-backdrop-filter: blur(22px);
}

.dialog-window__header {
  display: flex;
  min-height: 72px;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 18px 24px;
  border-bottom: 1px solid var(--dialog-window-divider);
}

.dialog-window__title {
  margin: 0;
  color: var(--astro-text);
  font-size: 1.35rem;
  font-weight: 500;
  line-height: 1.35;
  letter-spacing: -0.025em;
}

.dialog-window__content {
  min-height: 0;
  flex: 1 1 auto;
  overflow: auto;
  padding: 24px;
}

.dialog-window__footer {
  display: flex;
  min-height: 72px;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  padding: 14px 20px;
  border-top: 1px solid var(--dialog-window-divider);
}

.v-theme--light .dialog-window {
  --dialog-window-bg: rgba(250, 250, 249, 0.96);
  --dialog-window-shadow: 0 18px 48px rgba(35, 42, 58, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.86);
  --dialog-window-divider: rgba(104, 116, 137, 0.18);
}

.v-theme--dark .dialog-window {
  --dialog-window-bg: rgba(30, 38, 56, 0.98);
  --dialog-window-shadow: 0 22px 54px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(212, 220, 241, 0.06);
  --dialog-window-divider: rgba(212, 220, 241, 0.11);
}

@media (max-width: 600px) {
  .dialog-window {
    max-height: 94vh;
    border-radius: 12px;
  }

  .dialog-window__header {
    min-height: 62px;
    padding: 14px 18px;
  }

  .dialog-window__content {
    padding: 18px;
  }

  .dialog-window__footer {
    min-height: 64px;
    padding: 12px 14px;
  }
}
</style>
