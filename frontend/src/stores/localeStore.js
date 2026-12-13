//ASTROLoger\frontend\src\stores\localeStore.js

import { defineStore } from 'pinia'
import { ref, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { availableLocales, preferredLocale } from '../i18n'

export const useLocaleStore = defineStore('locale', () => {
  const { locale } = useI18n()
  
  const savedLocale = localStorage.getItem('locale')
  const defaultLocale = availableLocales.includes(preferredLocale)
    ? preferredLocale
    : (availableLocales[0] || 'en')
  const initialLocale = savedLocale && availableLocales.includes(savedLocale) ? savedLocale : defaultLocale
  
  const currentLocale = ref(initialLocale)
  
  const setLocale = (lang) => {
    if (availableLocales.includes(lang)) {
      currentLocale.value = lang
      locale.value = lang
      localStorage.setItem('locale', lang)
    }
  }
  
  // Сортируем локали по алфавиту
  const sortedLocales = computed(() => [...availableLocales].sort())
  
  setLocale(currentLocale.value)
  
  watch(currentLocale, (newVal) => {
    locale.value = newVal
    localStorage.setItem('locale', newVal)
  })
  
  return { currentLocale, setLocale, availableLocales, sortedLocales }
})
