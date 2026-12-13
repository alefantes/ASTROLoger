TODO: добавить 2 колонки для интро
<!--ASTROLoger\frontend\src\i18n.js-->>


<template>
  <v-app>
    <v-navigation-drawer v-model="drawer" temporary>
      <v-list nav>
        <v-list-item
          v-for="item in menuItems"
          :key="item.id || item.to"
          :to="item.to"
          class="astro-nav-btn"
          :title="item.title"
          :prepend-icon="item.icon"
          @click="drawer = false"
        />
      </v-list>
    </v-navigation-drawer>
    <v-app-bar app class="astro-app-bar" elevation="0">

      <v-app-bar-nav-icon
        v-if="!mdAndUp"
        @click="drawer = !drawer"
      />

      <v-app-bar-title class="astro-title">
        <span>{{ $t('app.title') }}</span>
        <button
          class="astro-version"
          type="button"
          :title="updateTooltip"
          @click="checkForUpdates(true)"
        >
          v{{ displayVersion }}
        </button>
      </v-app-bar-title>
      <v-btn
        v-if="updateAvailable"
        class="astro-update-btn"
        color="primary"
        variant="tonal"
        size="small"
        @click="installMacUpdate"
      >
        <v-icon v-if="!updateInstalling" start>mdi-download</v-icon>
        <span v-if="updateInstalling">{{ updateProgressLabel }}</span>
        <span v-else>{{ updateInfo.latest_version }} · {{ formatUpdateSize(updateInfo.asset?.size_bytes) }} MB</span>
        <v-progress-circular
          v-if="updateInstalling"
          class="ml-2"
          indeterminate
          :size="16"
          :width="2"
        />
      </v-btn>
      <v-spacer></v-spacer>


      <v-btn icon  astro-icon-btn @click="openSearch">
        <v-icon>mdi-magnify</v-icon>
      </v-btn>

      <template v-if="mdAndUp">
        <v-btn
          v-for="item in staticMenuItems"
          :key="item.id"
          :to="item.to"
          class="astro-nav-btn"
          variant="text"
        >
          {{ item.title }}
        </v-btn>

        <v-btn
          v-if="pluginMenuItems.length === 1"
          :key="pluginMenuItems[0].id"
          :to="pluginMenuItems[0].to"
          class="astro-nav-btn"
          variant="text"
        >
          <v-icon v-if="pluginMenuItems[0].icon" start>{{ pluginMenuItems[0].icon }}</v-icon>
          {{ pluginMenuItems[0].title }}
        </v-btn>

        <v-menu v-else-if="pluginMenuItems.length > 1" content-class="session-form-select-menu">
          <template #activator="{ props }">
            <v-btn
              v-bind="props"
              class="astro-nav-btn"
              variant="text"
            >
              
              {{ $t('settings.pluginsGroup') }}
            </v-btn>
          </template>
          <v-list nav>
            <v-list-item
              v-for="item in pluginMenuItems"
              :key="item.id"
              :to="item.to"
              :prepend-icon="item.icon"
              :title="item.title"
            />
          </v-list>
        </v-menu>
        <!--v-btn v-if="showIntroItem" class="astro-nav-btn " cl@click="showIntro = true">{{ $t('app.intro') }}</v-btn-->
      </template>

      <v-tooltip location="bottom">
        <template v-slot:activator="{ props }">
          <v-btn
            icon
            v-bind="props"
            @click="toggleFullscreen"
          >
            <v-icon>{{ isFullscreen ? 'mdi-arrow-collapse-all' : 'mdi-arrow-expand-all' }}</v-icon>
          </v-btn>
        </template>
        <span>{{ isFullscreen ? $t('app.exitFullscreen') : $t('app.enterFullscreen') }}</span>
      </v-tooltip>

      <v-menu>
        <template v-slot:activator="{ props: menuProps }">
          <v-tooltip location="bottom">
            <template v-slot:activator="{ props: tooltipProps }">
              <v-btn
                icon
                v-bind="Object.assign(menuProps, tooltipProps)"
              >
                <v-icon>{{ themeIcon }}</v-icon>
              </v-btn>
            </template>
            <span>{{ $t('theme.tooltip') }}</span>
          </v-tooltip>
        </template>
        <v-list>
          <v-list-item @click="setTheme('light')">
            <v-list-item-title>{{ $t('theme.light') }}</v-list-item-title>
          </v-list-item>
          <v-list-item @click="setTheme('dark')">
            <v-list-item-title>{{ $t('theme.dark') }}</v-list-item-title>
          </v-list-item>
          <v-list-item @click="setTheme('system')">
            <v-list-item-title>{{ $t('theme.system') }}</v-list-item-title>
          </v-list-item>
          <v-list-item @click="setTheme('auto')">
            <v-list-item-title>{{ $t('theme.auto') }}</v-list-item-title>
          </v-list-item>
        </v-list>
      </v-menu>

      <v-menu>
        <template v-slot:activator="{ props: menuProps }">
          <v-tooltip location="bottom">
            <template v-slot:activator="{ props: tooltipProps }">
              <v-btn
                icon
                v-bind="Object.assign(menuProps, tooltipProps)"
              >
                <v-icon>mdi-alphabetical-variant</v-icon>
              </v-btn>
            </template>
            <span>{{ $t('locale.tooltip') }}</span>
          </v-tooltip>
        </template>
        <v-list>
          <v-list-item
            v-for="lang in sortedLocales"
            :key="lang.code"
            @click="setLanguage(lang.code)"
          >
            <v-list-item-title>{{ lang.name }}</v-list-item-title>
          </v-list-item>
        </v-list>
      </v-menu>
    </v-app-bar>

    <v-main>
      <v-container fluid>
        <router-view v-slot="{ Component }">
          <keep-alive include="FitsViewerView">
            <component :is="Component" />
          </keep-alive>
        </router-view>
      </v-container>
    </v-main>

    <NotificationToast ref="toast" />

    <v-dialog
      v-model="showEulaDialog"
      persistent
      max-width="920"
      scrollable
    >
      <v-card class="eula-dialog">
        <v-card-title class="eula-dialog__title">
          {{ $t('eula.title') }}
        </v-card-title>

        <v-card-text>
          <div v-if="eulaLoading" class="eula-dialog__loading">
            <v-progress-circular indeterminate />
            <span>{{ $t('eula.loading') }}</span>
          </div>

          <v-alert
            v-else-if="eulaError"
            type="warning"
            variant="tonal"
            class="mb-4"
          >
            {{ eulaError }}
          </v-alert>

          <pre v-else class="eula-dialog__text">{{ eulaText }}</pre>

          <v-checkbox
            v-model="eulaConsent"
            :label="$t('eula.checkbox')"
            :disabled="eulaLoading || Boolean(eulaError)"
            hide-details
            class="mt-4"
          />
        </v-card-text>

        <v-card-actions>
          <v-spacer />
          <v-btn
            color="primary"
            :loading="eulaAccepting"
            :disabled="!eulaConsent || eulaLoading || Boolean(eulaError)"
            @click="acceptEula"
          >
            {{ $t('eula.accept') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Оверлей глобального поиска -->
    <div v-if="showSearch" class="search-overlay" @click.self="closeSearch">
      <div class="search-container">
        <v-text-field
          ref="searchInputRef"
          v-model="searchQuery"
          variant="outlined"
          density="comfortable"
          :placeholder="$t('search.desc')"
          hide-details
          autofocus
          @keyup.enter="performSearch"
          @keyup.esc="closeSearch"
          class="search-field"
        >
          <template v-slot:prepend-inner>
            <v-icon>mdi-magnify</v-icon>
          </template>
        </v-text-field>

        <!-- Результаты поиска -->
        <div v-if="searchPerformed" class="search-results">
          <div v-if="searchResults.length === 0" class="no-results">
            {{ $t('search.noresults') }}
          </div>
          <div v-else>
            <div
              v-for="session in searchResults"
              :key="session.id"
              class="result-item"
              @click="goToSession(session.id)"
            >
              <div class="result-title">{{ session.title }}</div>
              <div class="result-details">
                <span v-if="session.object_name">{{ session.object_name }}</span>
                <span v-if="session.train?.name"> · {{ session.train.name }}</span>
              </div>
            </div>

            <!-- Пагинация -->
            <div v-if="totalPages > 1" class="pagination">
              <v-btn
                icon
                size="small"
                variant="text"
                @click="changePage(currentPage - 1)"
                :disabled="currentPage === 1"
              >
                <v-icon>mdi-chevron-left</v-icon>
              </v-btn>
              <span class="page-info">{{ currentPage }} / {{ totalPages }}</span>
              <v-btn
                icon
                size="small"
                variant="text"
                @click="changePage(currentPage + 1)"
                :disabled="currentPage === totalPages"
              >
                <v-icon>mdi-chevron-right</v-icon>
              </v-btn>
            </div>
          </div>
        </div>

        <div class="search-hint">{{ $t('search.hint') }}</div>
      </div>
    </div>


<div
  v-if="showIntro"
  class="intro-overlay"
  @click.self="showIntro = false"
>
  <div class="intro-container">
    <v-btn
      icon
      class="intro-close"
      @click="showIntro = false"
    >
      <v-icon>mdi-close</v-icon>
    </v-btn>

    <img
      src="/intro/astrologer-intro.png"
      alt="ASTROLoger"
      class="intro-image"
    >

    <div class="intro-text">
      <div class="intro-title">
        ASTROLoger
      </div>

      <div class="intro-title-small">
        {{ $t('app.introTagline') }}
      </div>

      <div class="intro-version">
        {{ $t('settings.backendVersion') }}: {{ backendVersion }}
      </div>

      <div class="intro-version">
        {{ $t('settings.apiVersion') }}: {{ apiVersion }}
      </div>

      <div class="intro-version">
        {{ $t('settings.frontendVersion') }}: {{ frontendVersion }}
      </div>
    </div>
  </div>
</div>

  </v-app>
</template>

<script setup>
import { computed, ref, provide, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useThemeStore } from './stores/themeStore'
import { useLocaleStore } from './stores/localeStore'
import { useDisplay } from 'vuetify'
import { availableLocales } from './i18n'
import NotificationToast from './components/elements/NotificationToast.vue'
import axios from 'axios'
import { FRONTEND_VERSION } from '../src/version.js'
import { loadModules, getZoneModules } from './plugins/pluginManager'

const router = useRouter()
const { t, te } = useI18n()
const drawer = ref(false)
const { mdAndUp } = useDisplay()
const themeStore = useThemeStore()
const localeStore = useLocaleStore()

const toast = ref(null)
const showIntroItem = true
const isFullscreen = ref(false)

provide('showToast', (message, type = 'success') => {
  if (toast.value) {
    toast.value.showNotification(message, type)
  }
})

const themeIcon = computed(() => {
  switch (themeStore.mode) {
    case 'light': return 'mdi-white-balance-sunny'
    case 'dark': return 'mdi-weather-night'
    case 'system': return 'mdi-desktop-classic'
    case 'auto': return 'mdi-clock-outline'
    default: return 'mdi-theme-light-dark'
  }
})



const staticMenuItems = computed(() => [
  { id: 'sessions', to: '/', title: t('app.sessions') },
  { id: 'favorites', to: '/favorites', title: t('app.favorites') },
  { id: 'calendar', to: '/calendar', title: t('app.calendar') },
  { id: 'equipment', to: '/equipment', title: t('app.equipment') },
  { id: 'light-map', to: '/light-map', title: t('app.lightMap') },
  { id: 'sky-map', to: '/sky-map', title: t('app.skyMap') },
  { id: 'fits-viewer', to: '/fits-viewer', title: t('app.fitsViewer') },
  { id: 'settings', to: '/settings', title: t('app.settings') }
])

const pluginMenuItems = computed(() => {
  return getZoneModules('main_menu')
    .map((plugin) => ({
      id: plugin.id,
      to: plugin.path || (plugin.routeName ? { name: plugin.routeName } : null),
      title: plugin.title || plugin.label || plugin.displayName,
      icon: plugin.icon
    }))
    .filter((item) => item.to)
})

const menuItems = computed(() => [
  ...staticMenuItems.value,
  ...pluginMenuItems.value
])


async function fetchVersions() {
  try {
    const res = await axios.get('/api/v1/version/')
    backendVersion.value = res.data.backend
    apiVersion.value = res.data.api
  } catch (err) {
    console.error('Failed to load versions', err)
    backendVersion.value = '—'
    apiVersion.value = '—'
  }
}

async function checkForUpdates(showResult = false) {
  updateChecking.value = true
  try {
    const res = await axios.get('/api/v1/version/update')
    updateInfo.value = res.data || {}
    if (showResult) {
      if (updateInfo.value.update_available) {
        toast.value?.showNotification(
          t('updates.available', { version: updateInfo.value.latest_version }),
          'info'
        )
      } else if (updateInfo.value.error) {
        toast.value?.showNotification(
          updateInfo.value.platform === 'windows' ? t('updates.checkError') : updateInfo.value.error,
          'warning'
        )
      } else {
        toast.value?.showNotification(t('updates.upToDate'), 'success')
      }
    }
  } catch (err) {
    const message = navigator.userAgent.includes('Windows')
      ? t('updates.checkError')
      : err.response?.data?.detail || t('updates.checkError')
    updateInfo.value = { error: message }
    if (showResult) toast.value?.showNotification(message, 'warning')
  } finally {
    updateChecking.value = false
  }
}

async function installMacUpdate() {
  updateInstalling.value = true
  updateProgress.value = { phase: 'preparing' }
  try {
    const res = await axios.post('/api/v1/version/update/install-macos')
    const isWindows = res.data?.platform === 'windows'
    toast.value?.showNotification(
      isWindows ? t('updates.downloadStarted') : res.data?.message || t('updates.installStarted'),
      'success'
    )
    startUpdateProgressPolling()
  } catch (err) {
    const message = updateInfo.value?.platform === 'windows'
      ? t('updates.installError')
      : err.response?.data?.detail || t('updates.installError')
    toast.value?.showNotification(message, 'error')
    updateInstalling.value = false
  }
}

function startUpdateProgressPolling() {
  if (updateProgressTimer.value) clearInterval(updateProgressTimer.value)
  updateProgressTimer.value = setInterval(async () => {
    try {
      const res = await axios.get('/api/v1/version/update/progress')
      updateProgress.value = res.data || {}
      if (updateProgress.value.phase === 'error') {
        clearInterval(updateProgressTimer.value)
        updateProgressTimer.value = null
        updateInstalling.value = false
        const message = updateInfo.value?.platform === 'windows'
          ? t('updates.installError')
          : updateProgress.value.error || t('updates.installError')
        toast.value?.showNotification(message, 'error')
      }
    } catch {
      // The app closes while the updater replaces the installed files.
    }
  }, 500)
}

function formatUpdateSize(sizeBytes) {
  const sizeMb = Number(sizeBytes) / (1024 * 1024)
  return Number.isFinite(sizeMb) && sizeMb > 0 ? sizeMb.toFixed(1) : '—'
}

function setLanguage(lang) {
  localeStore.setLocale(lang)
}

function setTheme(mode) {
  themeStore.mode = mode
}

function getFullscreenElement() {
  return document.fullscreenElement || document.webkitFullscreenElement || null
}

function syncFullscreenState() {
  isFullscreen.value = Boolean(getFullscreenElement())
}

async function toggleFullscreen() {
  try {
    if (getFullscreenElement()) {
      const exitFullscreen = document.exitFullscreen || document.webkitExitFullscreen
      if (exitFullscreen) await exitFullscreen.call(document)
    } else {
      const target = document.documentElement
      const requestFullscreen = target.requestFullscreen || target.webkitRequestFullscreen
      if (requestFullscreen) await requestFullscreen.call(target)
    }
    syncFullscreenState()
  } catch (error) {
    console.error('Fullscreen toggle failed:', error)
  }
}

const sortedLocales = computed(() => {
  return [...availableLocales]
    .map(code => ({ code, name: t(`locale.${code}`) }))
    .sort((a, b) => a.name.localeCompare(b.name))
})

// ========== Поиск ==========
const showSearch = ref(false)
const searchQuery = ref('')
const searchInputRef = ref(null)
const searchResults = ref([])
const searchPerformed = ref(false)
const currentPage = ref(1)
const totalResults = ref(0)
const resultsPerPage = 5

const showIntro = ref(false)
const backendVersion = ref('')
const apiVersion = ref('')
const frontendVersion = ref(FRONTEND_VERSION)
const updateChecking = ref(false)
const updateInstalling = ref(false)
const updateInfo = ref({})
const updateProgress = ref({})
const updateProgressTimer = ref(null)
const showEulaDialog = ref(false)
const eulaLoading = ref(false)
const eulaAccepting = ref(false)
const eulaConsent = ref(false)
const eulaText = ref('')
const eulaError = ref('')

const totalPages = computed(() => Math.ceil(totalResults.value / resultsPerPage))
const displayVersion = computed(() => backendVersion.value || FRONTEND_VERSION)
const updateAvailable = computed(() => Boolean(updateInfo.value?.update_available))
const updateProgressLabel = computed(() => {
  const phase = updateProgress.value?.phase || 'preparing'
  if (phase === 'downloading') {
    const totalBytes = Number(updateProgress.value.total_bytes)
    const downloadedBytes = Number(updateProgress.value.downloaded_bytes || 0)
    if (totalBytes > 0) {
      const percent = Math.min(100, Math.floor((downloadedBytes / totalBytes) * 100))
      return `${t('updates.downloading')} ${percent}%`
    }
  }
  const key = `updates.${phase}`
  return te(key) ? t(key) : t('updates.installing')
})
const updateTooltip = computed(() => {
  if (updateInstalling.value) return updateProgressLabel.value
  if (updateChecking.value) return t('updates.checking')
  if (updateAvailable.value) {
    return t('updates.available', { version: updateInfo.value.latest_version })
  }
  if (updateInfo.value?.error) {
    return updateInfo.value.platform === 'windows' ? t('updates.checkError') : updateInfo.value.error
  }
  if (updateInfo.value?.supported === false) return updateInfo.value.message
  return t('updates.upToDate')
})

async function fetchEulaStatus() {
  eulaLoading.value = true
  eulaError.value = ''

  try {
    const response = await axios.get('/api/v1/eula/', {
      params: { locale: localeStore.currentLocale }
    })
    const data = response.data || {}

    showEulaDialog.value = Boolean(data.must_accept)
    eulaText.value = data.text || ''
    eulaConsent.value = false
  } catch (error) {
    console.error('Failed to load EULA status:', error)
    showEulaDialog.value = true
    eulaError.value = t('eula.loadError')
  } finally {
    eulaLoading.value = false
  }
}

async function acceptEula() {
  if (!eulaConsent.value) return

  eulaAccepting.value = true
  eulaError.value = ''

  try {
    await axios.post('/api/v1/eula/accept')
    showEulaDialog.value = false
  } catch (error) {
    console.error('Failed to accept EULA:', error)
    eulaError.value = t('eula.acceptError')
  } finally {
    eulaAccepting.value = false
  }
}

async function performSearch() {
  const query = searchQuery.value.trim()
  if (!query) {
    searchResults.value = []
    searchPerformed.value = false
    totalResults.value = 0
    return
  }

  try {
    const response = await axios.get('/api/v1/sessions/search/', {
      params: {
        q: query,
        skip: (currentPage.value - 1) * resultsPerPage,
        limit: resultsPerPage
      }
    })
    searchResults.value = response.data.items
    totalResults.value = response.data.total
    searchPerformed.value = true
  } catch (error) {
    console.error('Search error:', error)
    searchResults.value = []
    totalResults.value = 0
  }
}

function changePage(page) {
  if (page < 1 || page > totalPages.value) return
  currentPage.value = page
  performSearch()
}

function goToSession(id) {
  closeSearch()
  router.push(`/sessions/${id}`)
}

function openSearch() {
  showSearch.value = true
  searchQuery.value = ''
  searchResults.value = []
  searchPerformed.value = false
  totalResults.value = 0
  currentPage.value = 1
  nextTick(() => {
    if (searchInputRef.value) {
      const input = searchInputRef.value.$el.querySelector('input')
      if (input) input.focus()
    }
  })
}

function closeSearch() {
  showSearch.value = false
  searchQuery.value = ''
  searchResults.value = []
  searchPerformed.value = false
}


watch(searchQuery, () => {
  currentPage.value = 1
})

onMounted(async () => {
  await fetchVersions()
  checkForUpdates(false)
  fetchEulaStatus()
  window.__ASTROLOGER_ROUTER__ = router
  document.addEventListener('fullscreenchange', syncFullscreenState)
  document.addEventListener('webkitfullscreenchange', syncFullscreenState)
  syncFullscreenState()
  await loadModules()
})

onUnmounted(() => {
  document.removeEventListener('fullscreenchange', syncFullscreenState)
  document.removeEventListener('webkitfullscreenchange', syncFullscreenState)
})

watch(showIntro, (newVal) => {
  if (newVal) {
    fetchVersions()
  }
})

watch(() => localeStore.currentLocale, () => {
  if (showEulaDialog.value) {
    fetchEulaStatus()
  }
})

</script>

<style scoped>
.astro-title :deep(.v-toolbar-title__placeholder) {
  display: flex;
  align-items: baseline;
  gap: 10px;
  min-width: 0;
}

.astro-version {
  appearance: none;
  border: 0;
  background: transparent;
  color: var(--astro-muted);
  cursor: pointer;
  font: 700 0.78rem/1 var(--font-mono, ui-monospace, SFMono-Regular, Menlo, monospace);
  padding: 2px 0;
  white-space: nowrap;
}

.astro-version:hover {
  color: var(--astro-primary);
}

.astro-update-btn {
  flex: 0 0 auto;
  margin-left: 8px;
}

.eula-dialog :deep(.v-card-text) {
  max-height: 70vh;
}

.eula-dialog__title {
  white-space: normal;
}

.eula-dialog__loading {
  min-height: 220px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: var(--astro-muted);
}

.eula-dialog__text {
  margin: 0;
  padding: 16px;
  max-height: 54vh;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-word;
  border: 1px solid rgba(132, 143, 160, 0.22);
  border-radius: 8px;
  font-family: inherit;
  font-size: 0.92rem;
  line-height: 1.55;
  color: var(--astro-text);
  background: rgba(132, 143, 160, 0.08);
}

.search-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  z-index: 9999;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding-top: 10vh;
}

.search-container {
  width: 90%;
  max-width: 560px;
  background: transparent;
}

.search-field {
  background: var(--v-theme-surface);
  border-radius: 10px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  color: rgba(255, 255, 255, 1);
  transition: all 0.2s ease;
}

.search-field :deep(.v-field) {
  border-radius: 10px !important;
  background-color: var(--v-theme-surface) !important;
}

.search-results {
  margin-top: 16px;
  background: rgba(255, 255, 255, 0.1); /* светлая тема */
  backdrop-filter: blur(8px);
  border-radius: 12px;
  max-height: 480px;
  overflow-y: auto;
  padding: 8px 0;
}



/* темная тема */
.v-theme--dark .search-results {
  background: rgba(255, 255, 255, 0.3);
}

.result-item {
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  transition: background 0.2s;
}
.result-item:hover {
  background: rgba(255, 255, 255, 0.3);
}

.result-title {
  font-size: 1rem;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 4px;
}
.result-details {
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.6);
}
.no-results {
  padding: 24px 16px;
  text-align: center;
  color: rgba(255, 255, 255, 0.6);
}
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
}
.page-info {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.875rem;
}
.search-hint {
  text-align: center;
  margin-top: 12px;
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.6);
  letter-spacing: 0.5px;
}

.dark-theme .search-field :deep(.v-field) {
  background-color: #1e1e1e !important;
  color: rgba(255, 255, 255, 0.7);
}


.intro-overlay {
  position: fixed;
  inset: 0;
  z-index: 10000;
  background: rgba(0, 0, 0, 0.75);
  backdrop-filter: blur(8px);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.intro-container {
  position: relative;
  width: min(100vw, 1300px);
  max-height: 100vh;
  border-radius: 27px;
  overflow: hidden;
}

.intro-image {
  display: block;
  width: 100%;
  height: auto;
  border-radius: 0;
}

.intro-text {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  color: white;
  text-shadow:
    0 2px 4px rgba(0,0,0,.7),
    0 4px 12px rgba(0,0,0,.8);
  font-family: Roboto, sans-serif;
}

.intro-title {
  font-size: 6em;
  letter-spacing: 0.2rem;
  margin-bottom: 24px;
  font-weight: 100;
}

.intro-title-small {
  font-size: 3em;
  letter-spacing: 0.2rem;
  margin-bottom: 24px;
  font-weight: 100;
}

.intro-version {
  font-size: 1.1rem;
  font-weight:100;
}

.intro-close {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 20;
  background-color: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  backdrop-filter: blur(8px);
}
.intro-close:hover {
  background-color: rgba(255, 255, 255, 0.7);
}


@media (max-width: 960px) {
  .intro-title {
    font-size: 2.5rem;
  }

  .intro-version {
    font-size: 0.9rem;
  }
}

</style>
