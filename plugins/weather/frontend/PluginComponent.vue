<!--ASTROLoger\plugins\public\weather\frontend\PluginComponent.vue-->

<template>
  <v-container fluid class="weather-page">
    <DialogCard class="weather-page__hero">
      <div class="weather-header">
        <div>
          <div class="text-overline opacity-80">ASTROloger Weather</div>
          <h1 class="weather-title">{{ wt('title') }}</h1>
          <div class="weather-subtitle">
            {{ locationLabel }}
          </div>
        </div>

        <v-btn
          variant="tonal"
          rounded="xl"
          prepend-icon="mdi-crosshairs-gps"
          :loading="loadingLocation"
          @click="detectLocation"
        >
          {{ wt('myPlace') }}
        </v-btn>
      </div>

      <v-alert
        v-if="error"
        type="warning"
        variant="tonal"
        class="mb-4"
      >
        {{ error }}
      </v-alert>

      <div v-if="loadingWeather" class="weather-loading">
        <v-progress-circular indeterminate />
        <span>{{ wt('loading') }}</span>
      </div>

      <template v-else>
        <v-row dense class="weather-layout">
          <v-col cols="12" md="6">
            <div class="forecast-card">
              <div class="section-title">
                <v-icon class="mr-2">mdi-calendar</v-icon>
                {{ wt('dailyForecast') }}
              </div>

              <div
                v-for="day in dailyForecast"
                :key="day.date"
                class="forecast-row"
              >
                <div class="forecast-day">
                  {{ day.label }}
                </div>

                <v-icon class="forecast-icon">
                  {{ getWeatherIcon(day.weather_code) }}
                </v-icon>

                <div class="forecast-temp">
                  {{ Math.round(day.temp_min) }}° / {{ Math.round(day.temp_max) }}°
                </div>

                <div class="forecast-clouds" :title="wt('cloudCover')">
                  <v-icon size="15">mdi-weather-cloudy</v-icon>
                  <span>{{ Math.round(day.clouds) }}%</span>
                </div>
              </div>
            </div>
          </v-col>

          <v-col cols="12" md="6">
            <div class="weather-main-card">
              <div>
                <v-icon size="56" class="weather-icon">
                  {{ weatherIcon }}
                </v-icon>
              </div>

              <div class="weather-temp-block">
                <div class="weather-temp">
                  {{ roundedTemp }}°
                </div>
                <div class="weather-desc">
                  {{ weatherDescription }}
                </div>
              </div>

              <div class="weather-meta">
                <div>{{ currentTime }}</div>
                <div>{{ wt('updatedNow') }}</div>
              </div>
            </div>

            <v-row class="weather-details mt-3" dense>
              <v-col cols="6" sm="3">
                <div class="mini-card">
                  <v-icon>mdi-water-percent</v-icon>
                  <div class="mini-label">{{ wt('humidity') }}</div>
                  <div class="mini-value">{{ weather?.relative_humidity_2m ?? '—' }}%</div>
                </div>
              </v-col>

              <v-col cols="6" sm="3">
                <div class="mini-card">
                  <v-icon>mdi-weather-windy</v-icon>
                  <div class="mini-label">{{ wt('wind') }}</div>
                  <div class="mini-value">{{ weather?.wind_speed_10m ?? '—' }} {{ wt('kmh') }}</div>
                </div>
              </v-col>

              <v-col cols="6" sm="3">
                <div class="mini-card">
                  <v-icon>mdi-weather-cloudy</v-icon>
                  <div class="mini-label">{{ wt('cloudCover') }}</div>
                  <div class="mini-value">{{ weather?.cloud_cover ?? '—' }}%</div>
                </div>
              </v-col>

              <v-col cols="6" sm="3">
                <div class="mini-card">
                  <v-icon>mdi-weather-pouring</v-icon>
                  <div class="mini-label">{{ wt('precipitation') }}</div>
                  <div class="mini-value">{{ weather?.precipitation ?? '—' }} {{ wt('mm') }}</div>
                </div>
              </v-col>
            </v-row>

            <div class="astro-card mt-3">
              <div class="astro-title">
                <v-icon class="mr-2">mdi-telescope</v-icon>
                {{ wt('astroConditions') }}
              </div>

              <div class="astro-score">
                {{ astroScoreLabel }}
              </div>

              <div class="astro-note">
                {{ astroNote }}
              </div>
            </div>
          </v-col>
        </v-row>
        <a
          class="weather-attribution"
          href="https://open-meteo.com/"
          target="_blank"
          rel="noopener noreferrer"
        >
          {{ wt('dataSource') }}
        </a>
      </template>
    </DialogCard>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import DialogCard from '@/components/elements/DialogCard.vue'

const CURRENT_LOCATION_VALUE = '__current_location__'

const messages = {
  en: {
    title: 'Weather',
    myPlace: 'My place',
    loading: 'Loading weather...',
    dailyForecast: 'Daily forecast',
    dataSource: 'Weather data by Open-Meteo.com',
    cloudCover: 'Cloud cover',
    updatedNow: 'Updated now',
    humidity: 'Humidity',
    wind: 'Wind',
    precipitation: 'Precipitation',
    astroConditions: 'Astrophotography conditions',
    kmh: 'km/h',
    mm: 'mm',
    currentLocation: 'My location',
    scoreExcellent: 'Excellent',
    scoreNormal: 'Fair',
    scoreWeak: 'Weak',
    scorePoor: 'Poor',
    notePrecipitation: 'There is precipitation, so conditions are poor for imaging.',
    noteClouds: 'Too many clouds, the sky will probably be covered.',
    noteWind: 'Strong wind may cause tracking issues and vibrations.',
    noteHumidity: 'Very high humidity, there is a risk of dew on the optics.',
    noteGood: 'Good conditions: few clouds and moderate wind.',
    noteAverage: 'Conditions are average. Check cloud cover again before heading out.',
    fetchError: 'Failed to get weather',
    loadError: 'Failed to load weather. Check your internet connection or try again later.',
    geolocationUnsupported: 'Your browser does not support geolocation.',
    geolocationError: 'Failed to get geolocation.',
    weatherFallback: 'Weather',
    today: 'Today',
    weatherCodes: {
      0: 'Clear sky',
      1: 'Mainly clear',
      2: 'Partly cloudy',
      3: 'Overcast',
      45: 'Fog',
      48: 'Depositing rime fog',
      51: 'Light drizzle',
      53: 'Drizzle',
      55: 'Dense drizzle',
      61: 'Slight rain',
      63: 'Rain',
      65: 'Heavy rain',
      71: 'Slight snow',
      73: 'Snow',
      75: 'Heavy snow',
      80: 'Rain showers',
      81: 'Heavy rain showers',
      82: 'Violent rain showers',
      95: 'Thunderstorm',
      96: 'Thunderstorm with hail',
      99: 'Heavy thunderstorm with hail'
    }
  },
  ru: {
    title: 'Погода',
    myPlace: 'Моё место',
    loading: 'Загружаю погоду...',
    dailyForecast: 'Прогноз по дням',
    dataSource: 'Данные о погоде: Open-Meteo.com',
    cloudCover: 'Облачность',
    updatedNow: 'Обновлено сейчас',
    humidity: 'Влажность',
    wind: 'Ветер',
    precipitation: 'Осадки',
    astroConditions: 'Условия для астрофото',
    kmh: 'км/ч',
    mm: 'мм',
    currentLocation: 'Моё местоположение',
    scoreExcellent: 'Отлично',
    scoreNormal: 'Нормально',
    scoreWeak: 'Слабо',
    scorePoor: 'Плохо',
    notePrecipitation: 'Есть осадки, для съемки условия плохие.',
    noteClouds: 'Слишком много облаков, небо, скорее всего, будет закрыто.',
    noteWind: 'Сильный ветер, возможны проблемы с ведением и вибрациями.',
    noteHumidity: 'Очень высокая влажность, есть риск росы на оптике.',
    noteGood: 'Хорошие условия: мало облаков и умеренный ветер.',
    noteAverage: 'Условия средние. Стоит дополнительно проверить облачность перед выездом.',
    fetchError: 'Не удалось получить погоду',
    loadError: 'Не удалось загрузить погоду. Проверь интернет или попробуй позже.',
    geolocationUnsupported: 'Браузер не поддерживает определение геопозиции.',
    geolocationError: 'Не удалось получить геопозицию.',
    weatherFallback: 'Погода',
    today: 'Сегодня',
    weatherCodes: {
      0: 'Ясно',
      1: 'Преимущественно ясно',
      2: 'Переменная облачность',
      3: 'Пасмурно',
      45: 'Туман',
      48: 'Изморозь',
      51: 'Легкая морось',
      53: 'Морось',
      55: 'Сильная морось',
      61: 'Небольшой дождь',
      63: 'Дождь',
      65: 'Сильный дождь',
      71: 'Небольшой снег',
      73: 'Снег',
      75: 'Сильный снег',
      80: 'Ливень',
      81: 'Сильный ливень',
      82: 'Очень сильный ливень',
      95: 'Гроза',
      96: 'Гроза с градом',
      99: 'Сильная гроза с градом'
    }
  }
}

const { locale } = useI18n()

const weatherLocale = computed(() => {
  const lang = String(locale.value || 'en').split('-')[0]
  return messages[lang] ? lang : 'en'
})

function wt(key) {
  return messages[weatherLocale.value]?.[key] ?? messages.en[key] ?? key
}

function weatherCodeText(code) {
  return messages[weatherLocale.value]?.weatherCodes?.[code] ?? messages.en.weatherCodes[code]
}

const loadingWeather = ref(false)
const loadingLocation = ref(false)
const error = ref('')

const latitude = ref(Number(localStorage.getItem('weather_lat')) || 52.0116)
const longitude = ref(Number(localStorage.getItem('weather_lon')) || 4.3571)
const cityName = ref(localStorage.getItem('weather_city') || 'Delft')

const weather = ref(null)
const daily = ref(null)

const locationName = computed(() => {
  if ([CURRENT_LOCATION_VALUE, 'Моё местоположение', 'My location'].includes(cityName.value)) {
    return wt('currentLocation')
  }
  return cityName.value
})

const locationLabel = computed(() => {
  return `${locationName.value} · ${latitude.value.toFixed(3)}, ${longitude.value.toFixed(3)}`
})

const roundedTemp = computed(() => {
  if (!weather.value || weather.value.temperature_2m === undefined) return '—'
  return Math.round(weather.value.temperature_2m)
})

const currentTime = computed(() => {
  if (!weather.value?.time) return ''
  return new Date(weather.value.time).toLocaleString(weatherLocale.value === 'ru' ? 'ru-RU' : 'en-US')
})

const weatherDescription = computed(() => {
  return getWeatherDescription(weather.value?.weather_code)
})

const weatherIcon = computed(() => {
  return getWeatherIcon(weather.value?.weather_code)
})

const astroScore = computed(() => {
  if (!weather.value) return 0

  const clouds = Number(weather.value.cloud_cover ?? 100)
  const wind = Number(weather.value.wind_speed_10m ?? 100)
  const precipitation = Number(weather.value.precipitation ?? 100)
  const humidity = Number(weather.value.relative_humidity_2m ?? 100)

  let score = 100

  score -= clouds * 0.55
  score -= Math.min(wind * 1.2, 25)
  score -= Math.min(precipitation * 25, 35)

  if (humidity > 80) score -= 15
  if (humidity > 90) score -= 10

  return Math.max(0, Math.round(score))
})

const astroScoreLabel = computed(() => {
  if (astroScore.value >= 75) return `${wt('scoreExcellent')} · ${astroScore.value}/100`
  if (astroScore.value >= 50) return `${wt('scoreNormal')} · ${astroScore.value}/100`
  if (astroScore.value >= 30) return `${wt('scoreWeak')} · ${astroScore.value}/100`
  return `${wt('scorePoor')} · ${astroScore.value}/100`
})

const astroNote = computed(() => {
  if (!weather.value) return ''

  const clouds = weather.value.cloud_cover ?? 0
  const wind = weather.value.wind_speed_10m ?? 0
  const precipitation = weather.value.precipitation ?? 0
  const humidity = weather.value.relative_humidity_2m ?? 0

  if (precipitation > 0) return wt('notePrecipitation')
  if (clouds > 70) return wt('noteClouds')
  if (wind > 25) return wt('noteWind')
  if (humidity > 90) return wt('noteHumidity')
  if (clouds < 25 && wind < 15) return wt('noteGood')

  return wt('noteAverage')
})

async function loadWeather() {
  loadingWeather.value = true
  error.value = ''

  try {
    const response = await fetch(
      `/api/v1/plugins/weather/current?latitude=${latitude.value}&longitude=${longitude.value}`
    )

    if (!response.ok) {
      throw new Error(wt('fetchError'))
    }

    const data = await response.json()
    weather.value = data.current
    daily.value = data.daily
  } catch (err) {
    console.error(err)
    error.value = wt('loadError')
  } finally {
    loadingWeather.value = false
  }
}

function detectLocation() {
  if (!navigator.geolocation) {
    error.value = wt('geolocationUnsupported')
    return
  }

  loadingLocation.value = true
  error.value = ''

  navigator.geolocation.getCurrentPosition(
    async (position) => {
      latitude.value = position.coords.latitude
      longitude.value = position.coords.longitude
      cityName.value = CURRENT_LOCATION_VALUE

      localStorage.setItem('weather_lat', String(latitude.value))
      localStorage.setItem('weather_lon', String(longitude.value))
      localStorage.setItem('weather_city', cityName.value)

      loadingLocation.value = false
      await loadWeather()
    },
    () => {
      loadingLocation.value = false
      error.value = wt('geolocationError')
    },
    {
      enableHighAccuracy: true,
      timeout: 10000
    }
  )
}

function getWeatherDescription(code) {
  return weatherCodeText(code) || wt('weatherFallback')
}

const dailyForecast = computed(() => {
  if (!daily.value?.time) return []
  return daily.value.time.map((date, index) => ({
    date,
    label: formatForecastDay(date),
    temp_max: daily.value.temperature_2m_max?.[index],
    temp_min: daily.value.temperature_2m_min?.[index],
    weather_code: daily.value.weather_code?.[index],
    clouds: daily.value.cloud_cover_mean?.[index] ?? 0
  }))
})

function formatForecastDay(dateValue) {
  const date = new Date(dateValue)
  const today = new Date()

  const isToday = date.toDateString() === today.toDateString()

  if (isToday) {
    return wt('today')
  }

  return date.toLocaleDateString(weatherLocale.value === 'ru' ? 'ru-RU' : 'en-US', {
    weekday: 'short',
    day: 'numeric',
    month: 'short'
  })
}

function getWeatherIcon(code) {
  if ([0].includes(code)) return 'mdi-weather-sunny'
  if ([1, 2].includes(code)) return 'mdi-weather-partly-cloudy'
  if ([3].includes(code)) return 'mdi-weather-cloudy'
  if ([45, 48].includes(code)) return 'mdi-weather-fog'
  if ([51, 53, 55, 61, 63, 65, 80, 81, 82].includes(code)) return 'mdi-weather-rainy'
  if ([71, 73, 75, 77, 85, 86].includes(code)) return 'mdi-weather-snowy'
  if ([95, 96, 99].includes(code)) return 'mdi-weather-lightning-rainy'

  return 'mdi-weather-partly-cloudy'
}



onMounted(loadWeather)
</script>

<style scoped>
.weather-page {
  min-height: calc(100vh - 64px);
  padding: 48px 5vw 64px !important;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  box-sizing: border-box;
  color: var(--astro-text);
  --weather-panel-bg: rgba(74, 116, 223, 0.07);
  --weather-panel-strong-bg: rgba(74, 116, 223, 0.11);
  --weather-rule: rgba(132, 143, 160, 0.24);
}

.weather-page__hero {
  width: min(100%, 1180px);
}

.weather-header,
.weather-main-card,
.astro-card,
.mini-card,
.weather-loading {
  position: relative;
  z-index: 1;
}

.weather-header {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: flex-start;
  margin-bottom: 22px;
}

.weather-header :deep(.v-btn) {
  border-radius: 12px !important;
  color: var(--astro-icon) !important;
}

.weather-title {
  font-size: clamp(32px, 3vw, 46px);
  line-height: 1;
  font-weight: 500;
  letter-spacing: -0.03em;
  color: var(--astro-text);
}

.weather-subtitle {
  margin-top: 6px;
  font-size: 16px;
  color: var(--astro-muted);
  opacity: 1;
}

.weather-main-card {
  min-height: 184px;
  border-radius: 10px;
  padding: 18px;
  display: flex;
  align-items: center;
  gap: 20px;
  background: var(--weather-panel-strong-bg);
  border: 1px solid var(--astro-card-border);
}

.weather-icon {
  color: var(--astro-icon);
}

.weather-temp-block {
  flex: 1;
}

.weather-temp {
  font-size: clamp(56px, 6vw, 82px);
  line-height: 0.9;
  font-weight: 700;
  letter-spacing: -0.04em;
  color: var(--astro-text);
}

.weather-desc {
  margin-top: 8px;
  font-size: 20px;
  font-weight: 500;
  color: var(--astro-text);
}

.weather-meta {
  text-align: right;
  color: var(--astro-muted);
}

.mini-card {
  min-height: 108px;
  border-radius: 10px;
  padding: 12px;
  background: var(--weather-panel-bg);
  border: 1px solid var(--astro-card-border);
}

.mini-card .v-icon {
  color: var(--astro-icon);
}

.mini-label {
  margin-top: 7px;
  color: var(--astro-muted);
  font-size: 14px;
}

.mini-value {
  margin-top: 3px;
  font-size: 20px;
  font-weight: 700;
  color: var(--astro-text);
}

.astro-card {
  border-radius: 10px;
  padding: 16px 18px;
  background: var(--weather-panel-strong-bg);
  border: 1px solid var(--astro-card-border);
}

.astro-title {
  display: flex;
  align-items: center;
  font-size: 16px;
  color: var(--astro-muted);
}

.astro-score {
  margin-top: 8px;
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--astro-text);
}

.astro-note {
  margin-top: 6px;
  max-width: 760px;
  color: var(--astro-muted);
}

.weather-loading {
  min-height: 240px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: var(--astro-muted);
}

.weather-attribution {
  display: inline-block;
  margin-top: 16px;
  color: var(--astro-muted);
  text-decoration: underline;
  text-underline-offset: 3px;
}

@media (max-width: 700px) {
  .weather-page {
    min-height: 0;
    align-items: flex-start;
    padding: 16px !important;
  }

  .weather-page__hero {
    width: 100%;
    padding: 18px;
    border-radius: 10px;
  }

  .weather-header {
    flex-direction: column;
  }

  .weather-main-card {
    flex-direction: column;
    align-items: flex-start;
  }

  .weather-meta {
    text-align: left;
  }
}

.weather-layout {
  position: relative;
  z-index: 1;
}

.forecast-card {
  min-height: 100%;
  border-radius: 10px;
  padding: 18px;
  background: var(--weather-panel-bg);
  border: 1px solid var(--astro-card-border);
}

.section-title {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  font-size: 16px;
  font-weight: 600;
  color: var(--astro-text);
}

.section-title .v-icon {
  color: var(--astro-icon);
}

.forecast-row {
  display: grid;
  grid-template-columns: 1.2fr 48px 1fr 60px;
  align-items: center;
  min-height: 48px;
  border-bottom: 1px solid var(--weather-rule);
}

.forecast-row:last-child {
  border-bottom: none;
}

.forecast-day {
  font-size: 15px;
  font-weight: 600;
  color: var(--astro-text);
}

.forecast-icon {
  color: var(--astro-icon);
}

.forecast-temp {
  font-size: 16px;
  font-weight: 700;
  text-align: right;
  color: var(--astro-text);
}

.forecast-clouds {
  font-size: 14px;
  color: var(--astro-muted);
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
}

@media (min-width: 1500px) {
  .weather-page__hero {
    width: 75%;
  }
}

:global(.v-theme--dark) .weather-page {
  --weather-panel-bg: rgba(122, 145, 210, 0.10);
  --weather-panel-strong-bg: rgba(122, 145, 210, 0.15);
  --weather-rule: rgba(190, 202, 232, 0.13);
}

</style>
