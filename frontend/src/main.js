//ASTROLoger/frontend/src/main.js
import { createApp } from 'vue'
import * as VueRuntime from 'vue'
import { createPinia } from 'pinia'
import * as PiniaRuntime from 'pinia'
import App from './App.vue'
import router from './router'
import * as VueRouterRuntime from 'vue-router'

// Vuetify
import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as VuetifyRuntime from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import '@mdi/font/css/materialdesignicons.css'

// i18n
import i18n, { initializeExternalLocales } from './i18n'
import * as VueI18nRuntime from 'vue-i18n'

import './assets/global.css'

globalThis.__ASTROLOGER_PLUGIN_RUNTIME__ = Object.freeze({
  vue: VueRuntime,
  vueI18n: VueI18nRuntime,
  pinia: PiniaRuntime,
  vueRouter: VueRouterRuntime,
  vuetify: VuetifyRuntime,
  vuetifyComponents: components,
  vuetifyDirectives: directives
})

const vuetify = createVuetify({
  components,
  directives,

  theme: {
    defaultTheme: 'dark',

    themes: {
      light: {
        colors: {
          primary: '#4a74df',
          error: '#e33d5a'
        }
      },

      dark: {
        colors: {
          primary: '#5d7df0',
          error: '#ff6f8c'
        }
      }
    }
  }
})


async function startApp() {
  await initializeExternalLocales()
  const app = createApp(App)
  app.use(createPinia())
  app.use(router)
  app.use(vuetify)
  app.use(i18n)
  app.mount('#app')
}

startApp()

// Регистрация Service Worker для кэширования тайлов карты
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js').then(reg => {
    console.log('Service Worker registered', reg)
  }).catch(err => {
    console.error('Service Worker registration failed', err)
  })
}
