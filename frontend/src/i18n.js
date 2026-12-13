//ASTROLoger\frontend\src\i18n.js

import { reactive } from 'vue'
import { createI18n } from 'vue-i18n'

const externalLocalesEnabled = import.meta.env.VITE_EXTERNAL_LOCALES === '1'
export const preferredLocale = externalLocalesEnabled ? 'en' : 'ru'

function loadLocaleMessages() {
  const modules = externalLocalesEnabled
    ? import.meta.glob('./locales/en.json', { eager: true })
    : import.meta.glob('./locales/*.json', { eager: true })
  const messages = {}
  for (const path in modules) {
    const locale = path.match(/\.\/locales\/(.+)\.json$/)[1]
    messages[locale] = modules[path].default
  }
  return messages
}

const messages = loadLocaleMessages()
export const availableLocales = reactive(Object.keys(messages))

const i18n = createI18n({
  legacy: false,
  locale: externalLocalesEnabled ? 'en' : 'ru',
  fallbackLocale: 'en',
  messages
})

export async function initializeExternalLocales() {
  if (!externalLocalesEnabled) return

  try {
    const response = await fetch('/api/v1/locales')
    if (!response.ok) throw new Error(`Locale request failed: ${response.status}`)
    const loadedMessages = await response.json()
    if (!loadedMessages || typeof loadedMessages !== 'object' || Array.isArray(loadedMessages)) return

    for (const [locale, localeMessages] of Object.entries(loadedMessages)) {
      if (!/^[A-Za-z0-9_-]+$/.test(locale)) continue
      if (!localeMessages || typeof localeMessages !== 'object' || Array.isArray(localeMessages)) continue
      if (locale === 'en') {
        i18n.global.mergeLocaleMessage(locale, localeMessages)
      } else {
        i18n.global.setLocaleMessage(locale, localeMessages)
      }
      if (!availableLocales.includes(locale)) availableLocales.push(locale)
    }
    availableLocales.sort()
  } catch (error) {
    console.error('Failed to load external locales; using bundled English.', error)
  }
}

export default i18n
