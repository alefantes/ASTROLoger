// frontend/src/stores/settingsStore.js
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useSettingsStore = defineStore('settings', () => {
  const hoverLightColor = ref(localStorage.getItem('hoverLightColor') || 'rgba(255, 200, 150, 0.15)')
  const hoverDarkColor = ref(localStorage.getItem('hoverDarkColor') || 'rgba(0, 0, 0, 0.1)')
  const itemsPerPage = ref(parseInt(localStorage.getItem('itemsPerPage')) || 6)

  const pageBgLightColor = ref(localStorage.getItem('pageBgLightColor') || '#ffffff')
  const pageBgDarkColor = ref(localStorage.getItem('pageBgDarkColor') || '#1e1e1e')
  const lightBackgroundType = ref(localStorage.getItem('lightBackgroundType') || 'default')
  const darkBackgroundType = ref(localStorage.getItem('darkBackgroundType') || 'default')
  const lightWallpaper = ref(localStorage.getItem('lightWallpaper') || '')
  const darkWallpaper = ref(localStorage.getItem('darkWallpaper') || '')
  const lightWallpaperVersion = ref(localStorage.getItem('lightWallpaperVersion') || '')
  const darkWallpaperVersion = ref(localStorage.getItem('darkWallpaperVersion') || '')

  const showMarkersOnMap = ref(localStorage.getItem('showMarkersOnMap') !== 'false')
  const lightMapOpacity = ref(parseFloat(localStorage.getItem('lightMapOpacity') || 0.7))
  const savedSkyMapStarLimit = parseFloat(localStorage.getItem('skyMapStarLimit') || '6')
  const skyMapStarLimit = ref([6, 8, 14].includes(savedSkyMapStarLimit) ? savedSkyMapStarLimit : 6)
  const skyMapShowGrid = ref(localStorage.getItem('skyMapShowGrid') !== 'false')
  const skyMapShowConstellations = ref(localStorage.getItem('skyMapShowConstellations') !== 'false')
  const skyMapShowConstellationBounds = ref(localStorage.getItem('skyMapShowConstellationBounds') !== 'false')
  const skyMapShowDSO = ref(localStorage.getItem('skyMapShowDSO') !== 'false')
  const skyMapShowStarLabels = ref(localStorage.getItem('skyMapShowStarLabels') === 'true')
  const skyMapShowDSOLabels = ref(localStorage.getItem('skyMapShowDSOLabels') === 'true')
  const skyMapShowPlanets = ref(localStorage.getItem('skyMapShowPlanets') !== 'false')
  const skyMapAnimatePlanets = ref(localStorage.getItem('skyMapAnimatePlanets') === 'true')
  const skyMapShowCapturedTargets = ref(localStorage.getItem('skyMapShowCapturedTargets') !== 'false')
  const savedSkyMapImageSurvey = localStorage.getItem('skyMapImageSurvey') || 'tess'
  const skyMapImageSurvey = ref(['tess', 'mellinger_red'].includes(savedSkyMapImageSurvey) ? savedSkyMapImageSurvey : 'tess')
  const skyMapAutoShowImageOnSearch = ref(localStorage.getItem('skyMapAutoShowImageOnSearch') !== 'false')
  const savedSkyMapPhotoLongPressMs = parseInt(localStorage.getItem('skyMapPhotoLongPressMs') || '300', 10)
  const skyMapPhotoLongPressMs = ref(
    Number.isFinite(savedSkyMapPhotoLongPressMs)
      ? Math.min(450, Math.max(200, savedSkyMapPhotoLongPressMs))
      : 300
  )
  const skyMapDateTime = ref(localStorage.getItem('skyMapDateTime') || '')
  const savedSkyMapVisibleCatalogs = localStorage.getItem('skyMapVisibleCatalogs')
  const skyMapVisibleCatalogs = ref(savedSkyMapVisibleCatalogs
    ? JSON.parse(savedSkyMapVisibleCatalogs)
    : null)
  const savedSkyMapCatalogColors = JSON.parse(localStorage.getItem('skyMapCatalogColors') || '{}')
  const skyMapCatalogColors = ref(savedSkyMapCatalogColors && typeof savedSkyMapCatalogColors === 'object' && !Array.isArray(savedSkyMapCatalogColors)
    ? savedSkyMapCatalogColors
    : {})
  const savedSkyMapCenter = JSON.parse(localStorage.getItem('skyMapCenter') || '[0, 0, 0]')
  const skyMapCenter = ref(Array.isArray(savedSkyMapCenter) ? savedSkyMapCenter : [0, 0, 0])
  const savedSkyMapZoom = parseFloat(localStorage.getItem('skyMapZoom') || '2')
  const skyMapZoom = ref(Number.isFinite(savedSkyMapZoom) ? savedSkyMapZoom : 2)

  // Состояние карты (zoom и центр)
  const mapZoom = ref(parseInt(localStorage.getItem('mapZoom') || 6))
  const mapCenter = ref(JSON.parse(localStorage.getItem('mapCenter') || '[55.751244, 37.618423]'))

  const cardBgLightColor = ref(localStorage.getItem('cardBgLightColor') || '#ffffff')
  const cardBgDarkColor = ref(localStorage.getItem('cardBgDarkColor') || '#1e1e1e')


  function setCardBgLightColor(color) {
    cardBgLightColor.value = color
    localStorage.setItem('cardBgLightColor', color)
  }

  function setCardBgDarkColor(color) {
    cardBgDarkColor.value = color
    localStorage.setItem('cardBgDarkColor', color)
  }


  function setHoverLightColor(color) {
    hoverLightColor.value = color
    localStorage.setItem('hoverLightColor', color)
  }

  function setHoverDarkColor(color) {
    hoverDarkColor.value = color
    localStorage.setItem('hoverDarkColor', color)
  }

  function setItemsPerPage(value) {
    itemsPerPage.value = value
    localStorage.setItem('itemsPerPage', value)
  }

  function setPageBgLightColor(color) {
    pageBgLightColor.value = color
    localStorage.setItem('pageBgLightColor', color)
  }

  function setPageBgDarkColor(color) {
    pageBgDarkColor.value = color
    localStorage.setItem('pageBgDarkColor', color)
  }

  function setLightBackgroundType(value) {
    lightBackgroundType.value = value
    localStorage.setItem('lightBackgroundType', value)
  }

  function setDarkBackgroundType(value) {
    darkBackgroundType.value = value
    localStorage.setItem('darkBackgroundType', value)
  }

  function setLightWallpaper(value) {
    lightWallpaper.value = value
    localStorage.setItem('lightWallpaper', value)
  }

  function setDarkWallpaper(value) {
    darkWallpaper.value = value
    localStorage.setItem('darkWallpaper', value)
  }

  function setLightWallpaperVersion(value) {
    lightWallpaperVersion.value = value
    localStorage.setItem('lightWallpaperVersion', value)
  }

  function setDarkWallpaperVersion(value) {
    darkWallpaperVersion.value = value
    localStorage.setItem('darkWallpaperVersion', value)
  }

  function setShowMarkersOnMap(value) {
    showMarkersOnMap.value = value
    localStorage.setItem('showMarkersOnMap', value)
  }

  function setLightMapOpacity(value) {
    lightMapOpacity.value = value
    localStorage.setItem('lightMapOpacity', value)
  }

  function setSkyMapStarLimit(value) {
    const limit = Number(value)
    if (![6, 8, 14].includes(limit)) return
    skyMapStarLimit.value = limit
    localStorage.setItem('skyMapStarLimit', limit)
  }

  function setSkyMapShowGrid(value) {
    skyMapShowGrid.value = value
    localStorage.setItem('skyMapShowGrid', value)
  }

  function setSkyMapShowConstellations(value) {
    skyMapShowConstellations.value = value
    localStorage.setItem('skyMapShowConstellations', value)
  }

  function setSkyMapShowConstellationBounds(value) {
    skyMapShowConstellationBounds.value = value
    localStorage.setItem('skyMapShowConstellationBounds', value)
  }

  function setSkyMapShowDSO(value) {
    skyMapShowDSO.value = value
    localStorage.setItem('skyMapShowDSO', value)
  }

  function setSkyMapShowStarLabels(value) {
    skyMapShowStarLabels.value = value
    localStorage.setItem('skyMapShowStarLabels', value)
  }

  function setSkyMapShowDSOLabels(value) {
    skyMapShowDSOLabels.value = value
    localStorage.setItem('skyMapShowDSOLabels', value)
  }

  function setSkyMapShowPlanets(value) {
    skyMapShowPlanets.value = value
    localStorage.setItem('skyMapShowPlanets', value)
  }

  function setSkyMapAnimatePlanets(value) {
    skyMapAnimatePlanets.value = value
    localStorage.setItem('skyMapAnimatePlanets', value)
  }

  function setSkyMapShowCapturedTargets(value) {
    skyMapShowCapturedTargets.value = Boolean(value)
    localStorage.setItem('skyMapShowCapturedTargets', skyMapShowCapturedTargets.value)
  }

  function setSkyMapImageSurvey(value) {
    if (!['tess', 'mellinger_red'].includes(value)) return
    skyMapImageSurvey.value = value
    localStorage.setItem('skyMapImageSurvey', value)
  }

  function setSkyMapAutoShowImageOnSearch(value) {
    skyMapAutoShowImageOnSearch.value = Boolean(value)
    localStorage.setItem('skyMapAutoShowImageOnSearch', skyMapAutoShowImageOnSearch.value)
  }

  function setSkyMapPhotoLongPressMs(value) {
    const duration = Number(value)
    if (!Number.isFinite(duration)) return
    const clampedDuration = Math.min(450, Math.max(200, Math.round(duration)))
    skyMapPhotoLongPressMs.value = clampedDuration
    localStorage.setItem('skyMapPhotoLongPressMs', clampedDuration)
  }

  function setSkyMapDateTime(value) {
    skyMapDateTime.value = value
    localStorage.setItem('skyMapDateTime', value)
  }

  function setSkyMapVisibleCatalogs(value) {
    const nextValue = Array.isArray(value)
      ? [...new Set(value.map(item => String(item || '').trim().toUpperCase()).filter(Boolean))]
      : null
    skyMapVisibleCatalogs.value = nextValue
    if (nextValue === null) {
      localStorage.removeItem('skyMapVisibleCatalogs')
    } else {
      localStorage.setItem('skyMapVisibleCatalogs', JSON.stringify(nextValue))
    }
  }

  function setSkyMapCatalogColor(catalogCode, color) {
    const code = String(catalogCode || '').trim().toUpperCase()
    const nextColor = String(color || '').trim()
    if (!code || !/^#[0-9a-f]{6}$/i.test(nextColor)) return
    skyMapCatalogColors.value = {
      ...skyMapCatalogColors.value,
      [code]: nextColor
    }
    localStorage.setItem('skyMapCatalogColors', JSON.stringify(skyMapCatalogColors.value))
  }

  function resetSkyMapCatalogColor(catalogCode) {
    const code = String(catalogCode || '').trim().toUpperCase()
    if (!code) return
    const nextColors = { ...skyMapCatalogColors.value }
    delete nextColors[code]
    skyMapCatalogColors.value = nextColors
    localStorage.setItem('skyMapCatalogColors', JSON.stringify(nextColors))
  }

  function setSkyMapCenter(value) {
    skyMapCenter.value = value
    localStorage.setItem('skyMapCenter', JSON.stringify(value))
  }

  function setSkyMapZoom(value) {
    skyMapZoom.value = value
    localStorage.setItem('skyMapZoom', value)
  }

  function setMapZoom(value) {
    mapZoom.value = value
    localStorage.setItem('mapZoom', value)
  }

  function setMapCenter(value) {
    // value должен быть массивом [lat, lng]
    mapCenter.value = value
    localStorage.setItem('mapCenter', JSON.stringify(value))
  }



  return {
    hoverLightColor,
    hoverDarkColor,
    itemsPerPage,
    pageBgLightColor,
    pageBgDarkColor,
    lightBackgroundType,
    darkBackgroundType,
    lightWallpaper,
    darkWallpaper,
    lightWallpaperVersion,
    darkWallpaperVersion,
    showMarkersOnMap,
    lightMapOpacity,
    skyMapStarLimit,
    skyMapShowGrid,
    skyMapShowConstellations,
    skyMapShowConstellationBounds,
    skyMapShowDSO,
    skyMapShowStarLabels,
    skyMapShowDSOLabels,
    skyMapShowPlanets,
    skyMapAnimatePlanets,
    skyMapShowCapturedTargets,
    skyMapImageSurvey,
    skyMapAutoShowImageOnSearch,
    skyMapPhotoLongPressMs,
    skyMapDateTime,
    skyMapVisibleCatalogs,
    skyMapCatalogColors,
    skyMapCenter,
    skyMapZoom,
    mapZoom,
    mapCenter,
    cardBgLightColor,     // экспортируем
    cardBgDarkColor,      // экспортируем
    setHoverLightColor,
    setHoverDarkColor,
    setItemsPerPage,
    setPageBgLightColor,
    setPageBgDarkColor,
    setLightBackgroundType,
    setDarkBackgroundType,
    setLightWallpaper,
    setDarkWallpaper,
    setLightWallpaperVersion,
    setDarkWallpaperVersion,
    setShowMarkersOnMap,
    setLightMapOpacity,
    setSkyMapStarLimit,
    setSkyMapShowGrid,
    setSkyMapShowConstellations,
    setSkyMapShowConstellationBounds,
    setSkyMapShowDSO,
    setSkyMapShowStarLabels,
    setSkyMapShowDSOLabels,
    setSkyMapShowPlanets,
    setSkyMapAnimatePlanets,
    setSkyMapShowCapturedTargets,
    setSkyMapImageSurvey,
    setSkyMapAutoShowImageOnSearch,
    setSkyMapPhotoLongPressMs,
    setSkyMapDateTime,
    setSkyMapVisibleCatalogs,
    setSkyMapCatalogColor,
    resetSkyMapCatalogColor,
    setSkyMapCenter,
    setSkyMapZoom,
    setMapZoom,
    setMapCenter,
    setCardBgLightColor,  // экспортируем
    setCardBgDarkColor,   // экспортируем
  }
})
