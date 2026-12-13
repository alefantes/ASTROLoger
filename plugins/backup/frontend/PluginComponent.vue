<template>
  <v-btn color="primary" @click="createBackup" :loading="loading">
    <v-icon left>mdi-database-backup</v-icon>
    {{ bt('createBackup') }}
  </v-btn>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import axios from 'axios'

const messages = {
  en: {
    createBackup: 'Create Database backup',
    backupCreated: 'Database backup created: {filename}. Only the database was copied; user photos and guiding logs are not copied.',
    databaseNotFound: 'Database file not found',
    createError: 'Error: {message}'
  },
  ru: {
    createBackup: 'Создать бэкап базы данных',
    backupCreated: 'Бэкап базы данных создан: {filename}. Скопирована только база данных; пользовательские фото и логи гидирования не копируются.',
    databaseNotFound: 'Файл базы данных не найден',
    createError: 'Ошибка: {message}'
  }
}

const { locale } = useI18n()

const backupLocale = computed(() => {
  const lang = String(locale.value || 'en').split('-')[0]
  return messages[lang] ? lang : 'en'
})

function bt(key, params = {}) {
  const template = messages[backupLocale.value]?.[key] ?? messages.en[key] ?? key
  return Object.entries(params).reduce(
    (text, [param, value]) => text.replaceAll(`{${param}}`, value ?? ''),
    template
  )
}

const loading = ref(false)

async function createBackup() {
  loading.value = true
  try {
    const res = await axios.post('/api/v1/plugins/backup/create')
    const data = res.data || {}

    if (data.success) {
      alert(bt('backupCreated', { filename: data.filename || data.message || '' }))
    } else if (data.message_key === 'database_not_found') {
      alert(bt('databaseNotFound'))
    } else {
      alert(bt('createError', { message: data.message || 'Unknown error' }))
    }
  } catch (err) {
    alert(bt('createError', { message: err.response?.data?.detail || err.message }))
  } finally {
    loading.value = false
  }
}
</script>
