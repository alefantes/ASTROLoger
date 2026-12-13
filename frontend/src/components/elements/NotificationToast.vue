<!--ASTROLoger\frontend\src\components\NotificationToast.vue-->


<template>
  <div class="notification-container">
    <v-snackbar
      v-model="visible"
      :timeout="timeout"
      :location="'top end'"
      variant="flat"
      :class="['astro-toast', `astro-toast--${type}`]"
    >
      <div class="astro-toast-content">
        <v-icon
          :icon="icon"
          class="astro-toast-icon"
          size="24"
        />

        <span class="astro-toast-message">
          {{ message }}
        </span>
      </div>

      <template #actions>
        <v-btn
          icon
          variant="text"
          class="astro-toast-close"
          @click="visible = false"
        >
          <v-icon>mdi-close</v-icon>
        </v-btn>
      </template>
    </v-snackbar>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const visible = ref(false)
const message = ref('')
const type = ref('success')
const icon = ref('mdi-check-circle')
const timeout = ref(4000)

function showNotification(msg, notificationType = 'success') {
  message.value = msg
  type.value = notificationType

  if (notificationType === 'success') {
    icon.value = 'mdi-check-circle'
  } else if (notificationType === 'error') {
    icon.value = 'mdi-alert-circle'
  } else if (notificationType === 'warning') {
    icon.value = 'mdi-alert'
  } else if (notificationType === 'info') {
    icon.value = 'mdi-information'
  } else {
    icon.value = 'mdi-bell-outline'
  }

  visible.value = true
}

defineExpose({ showNotification })
</script>

<style scoped>
.notification-container {
  position: fixed;
  top: 70px;
  right: 16px;
  z-index: 9999;
}
</style>