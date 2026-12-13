// frontend/src/stores/themeStore.js
import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { useTheme } from 'vuetify'
import { useSettingsStore } from './settingsStore'

export const useThemeStore = defineStore('theme', () => {
  const vuetifyTheme = useTheme()
  const settings = useSettingsStore()
  const mode = ref(localStorage.getItem('themeMode') || 'dark')
  const activeTheme = ref('dark')

  function wallpaperBackground(filename, version) {
    const safeFilename = encodeURIComponent(filename.trim())
    const versionQuery = version ? `?v=${encodeURIComponent(version)}` : ''
    return `url("/api/v1/wallpapers/file/${safeFilename}${versionQuery}")`
  }

  function updateHoverColor() {
    const color = activeTheme.value === 'light' ? settings.hoverLightColor : settings.hoverDarkColor
    document.documentElement.style.setProperty('--hover-color', color)
  }

  function updatePageBgColor() {
    const rootStyle = document.documentElement.style
    if (settings.lightBackgroundType === 'custom' && settings.lightWallpaper) {
      rootStyle.setProperty('--astro-wallpaper-light-image', wallpaperBackground(settings.lightWallpaper, settings.lightWallpaperVersion))
    } else {
      rootStyle.removeProperty('--astro-wallpaper-light-image')
    }
    if (settings.darkBackgroundType === 'custom' && settings.darkWallpaper) {
      rootStyle.setProperty('--astro-wallpaper-dark-image', wallpaperBackground(settings.darkWallpaper, settings.darkWallpaperVersion))
    } else {
      rootStyle.removeProperty('--astro-wallpaper-dark-image')
    }
    document.body.style.background = ''
  }


  function updateCardBgColor() {
    document.documentElement.style.setProperty('--card-bg-light', settings.cardBgLightColor)
    document.documentElement.style.setProperty('--card-bg-dark', settings.cardBgDarkColor)
  }

  // Новая функция для синхронизации класса dark-theme
  function updateDarkThemeClass() {
    if (activeTheme.value === 'dark') {
      document.documentElement.classList.add('dark-theme')
    } else {
      document.documentElement.classList.remove('dark-theme')
    }
  }

  function updateActiveTheme() {
    if (mode.value === 'light') {
      activeTheme.value = 'light'
    } else if (mode.value === 'dark') {
      activeTheme.value = 'dark'
    } else if (mode.value === 'system') {
      const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches
      activeTheme.value = isDark ? 'dark' : 'light'
    } else if (mode.value === 'auto') {
      const hour = new Date().getHours()
      activeTheme.value = (hour >= 6 && hour < 18) ? 'light' : 'dark'
    }
    //vuetifyTheme.global.name.value = activeTheme.value
    vuetifyTheme.change(activeTheme.value)
    updateHoverColor()
    updatePageBgColor()
    updateDarkThemeClass()
    updateCardBgColor()
    localStorage.setItem('themeMode', mode.value)
  }

  // Следим за изменениями цветов в настройках
  watch(() => settings.pageBgLightColor, () => updatePageBgColor())
  watch(() => settings.pageBgDarkColor, () => updatePageBgColor())
  watch(() => settings.lightBackgroundType, () => updatePageBgColor())
  watch(() => settings.darkBackgroundType, () => updatePageBgColor())
  watch(() => settings.lightWallpaper, () => updatePageBgColor())
  watch(() => settings.darkWallpaper, () => updatePageBgColor())
  watch(() => settings.lightWallpaperVersion, () => updatePageBgColor())
  watch(() => settings.darkWallpaperVersion, () => updatePageBgColor())
  watch(() => settings.hoverLightColor, () => updateHoverColor())
  watch(() => settings.hoverDarkColor, () => updateHoverColor())
  watch(() => settings.cardBgLightColor, () => updateCardBgColor())
  watch(() => settings.cardBgDarkColor, () => updateCardBgColor())
  watch(mode, () => updateActiveTheme())


  if (window.matchMedia) {
    const darkModeQuery = window.matchMedia('(prefers-color-scheme: dark)')
    darkModeQuery.addEventListener('change', () => {
      if (mode.value === 'system') updateActiveTheme()
    })
  }

  let interval = null
  const startAutoCheck = () => {
    if (interval) clearInterval(interval)
    interval = setInterval(() => {
      if (mode.value === 'auto') updateActiveTheme()
    }, 60000)
  }
  startAutoCheck()

  updateActiveTheme()

  return { mode, activeTheme, updateActiveTheme }
})
