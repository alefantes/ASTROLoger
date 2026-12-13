<template>
  <v-dialog
    :model-value="modelValue"
    max-width="400"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <v-card class="confirm-delete-dialog">
      <v-card-title class="confirm-delete-dialog__title">{{ title }}</v-card-title>
      <v-card-actions class="confirm-delete-dialog__actions">
        <v-spacer></v-spacer>
        <v-btn
          class="confirm-delete-dialog__cancel"
          @click="emit('update:modelValue', false)"
        >
          {{ $t('common.cancel') }}
        </v-btn>
        <v-btn
          class="confirm-delete-dialog__confirm"
          color="error"
          @click="emit('confirm')"
        >
          {{ confirm }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
defineProps({
  modelValue: {
    type: Boolean,
    required: true
  },
  title: {
    type: String,
    required: true
  },
  confirm: {
    type: String,
    required: true
  }
})

const emit = defineEmits(['update:modelValue', 'confirm'])
</script>

<style scoped>
.confirm-delete-dialog {
  position: relative;
  overflow: hidden !important;
  border: 1px solid var(--astro-card-border) !important;
  border-left: 4px solid var(--astro-delete) !important;
  border-radius: 10px !important;
  color: var(--astro-text) !important;
  backdrop-filter: blur(22px);
  -webkit-backdrop-filter: blur(22px);
}

.confirm-delete-dialog__title {
  padding: 24px 24px 18px !important;
  color: var(--astro-text) !important;
  font-size: 20px !important;
  font-weight: 500 !important;
  line-height: 1.35 !important;
  letter-spacing: -0.02em !important;
  white-space: normal !important;
}

.confirm-delete-dialog__actions {
  gap: 8px;
  padding: 10px 18px 18px !important;
}

.confirm-delete-dialog__cancel,
.confirm-delete-dialog__confirm {
  min-width: 104px;
  border-radius: 10px !important;
  font-weight: 600 !important;
  letter-spacing: 0.03em !important;
}

.confirm-delete-dialog__cancel {
  color: var(--astro-icon) !important;
}

.confirm-delete-dialog__confirm {
  background: rgba(227, 61, 90, 0.11) !important;
  color: var(--astro-delete) !important;
  border: 1px solid rgba(227, 61, 90, 0.24) !important;
  box-shadow: none !important;
}

.confirm-delete-dialog__confirm:hover {
  background: rgba(227, 61, 90, 0.18) !important;
}

.v-theme--light .confirm-delete-dialog {
  background:
    linear-gradient(
      135deg,
      rgba(227, 61, 90, 0.12),
      rgba(255, 255, 255, 0.92) 34%,
      rgba(248, 246, 242, 0.94)
    ) !important;
  box-shadow:
    0 16px 38px rgba(35, 42, 58, 0.14),
    inset 0 1px 0 rgba(255, 255, 255, 0.78) !important;
}

.v-theme--light .confirm-delete-dialog__cancel:hover {
  background: rgba(65, 83, 123, 0.08) !important;
}

.v-theme--dark .confirm-delete-dialog {
  background:
    linear-gradient(
      135deg,
      rgba(255, 111, 140, 0.14),
      rgba(30, 38, 56, 0.98) 34%,
      rgba(30, 38, 56, 0.98)
    ) !important;
  box-shadow:
    0 18px 46px rgba(0, 0, 0, 0.34),
    inset 0 1px 0 rgba(212, 220, 241, 0.07) !important;
}

.v-theme--dark .confirm-delete-dialog__cancel:hover {
  background: rgba(212, 220, 241, 0.10) !important;
}

.v-theme--dark .confirm-delete-dialog__confirm {
  background: rgba(255, 111, 140, 0.14) !important;
  border-color: rgba(255, 111, 140, 0.28) !important;
}

.v-theme--dark .confirm-delete-dialog__confirm:hover {
  background: rgba(255, 111, 140, 0.22) !important;
}
</style>
