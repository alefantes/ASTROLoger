<template>
  <v-container class="elements-view" fluid>
    <div class="elements-view__intro">
      <div>
        <div class="elements-view__eyebrow">{{ $t('elementsCatalog.brand') }}</div>
        <h1>{{ selectedName || $t('elementsCatalog.title') }}</h1>
        <p v-if="selectedName">{{ $t('elementsCatalog.previewDescription') }}</p>
        <p v-else>{{ $t('elementsCatalog.catalogDescription') }}</p>
      </div>
      <v-btn v-if="selectedName" :to="'/elements'" variant="tonal">{{ $t('elementsCatalog.allElements') }}</v-btn>
    </div>

    <template v-if="!selectedName">
      <div class="elements-view__catalog">
        <RouterLink
          v-for="element in elements"
          :key="element.name"
          class="elements-view__item"
          :to="`/elements/${element.name}`"
        >
          <span class="elements-view__item-icon"><v-icon icon="mdi-puzzle-outline" /></span>
          <span class="elements-view__item-copy">
            <strong>{{ element.name }}</strong>
            <small>{{ element.description }}</small>
          </span>
          <v-icon icon="mdi-chevron-right" class="elements-view__item-arrow" />
        </RouterLink>
      </div>
    </template>

    <template v-else-if="selectedComponent">
      <section class="elements-view__preview">
        <div class="elements-view__preview-heading">
          <div>
            <h2>{{ $t('elementsCatalog.preview') }}</h2>
            <p>{{ $t('elementsCatalog.themeDescription') }}</p>
          </div>
          <v-btn
            v-if="selectedName === 'DialogWindow'"
            color="primary"
            @click="previewOpen = true"
          >
            {{ $t('elementsCatalog.openExample') }}
          </v-btn>
          <v-btn
            v-else-if="selectedName === 'NotificationToast'"
            color="primary"
            @click="toastRef?.showNotification($t('elementsCatalog.toastMessage'), 'success')"
          >
            {{ $t('elementsCatalog.showNotification') }}
          </v-btn>
        </div>

        <div class="elements-view__stage" :class="{ 'elements-view__stage--dialog': isDialogPreview }">
          <template v-if="selectedName === 'DialogWindow'">
            <component
              :is="selectedComponent"
              v-model="previewOpen"
              :title="$t('elementsCatalog.sessionTitle')"
              :width="760"
              scrollable
            >
              <div class="preview-fields">
                <v-text-field :label="$t('elementsCatalog.name')" :model-value="$t('elementsCatalog.sessionName')" readonly />
                <v-text-field :label="$t('elementsCatalog.objectName')" :model-value="$t('elementsCatalog.objectValue')" readonly />
                <v-text-field :label="$t('elementsCatalog.coordinates')" model-value="05h 35m · −05° 23′" readonly />
                <v-textarea :label="$t('elementsCatalog.notes')" :model-value="$t('elementsCatalog.notesValue')" rows="3" readonly />
              </div>
              <template #actions>
                <v-btn variant="text" @click="previewOpen = false">{{ $t('common.cancel') }}</v-btn>
                <v-btn color="primary" @click="previewOpen = false">{{ $t('common.save') }}</v-btn>
              </template>
            </component>
          </template>

          <component
            v-else-if="selectedName === 'ConfirmDeleteDialog'"
            :is="selectedComponent"
            v-model="previewOpen"
            :title="$t('elementsCatalog.deleteSessionTitle')"
            :confirm="$t('common.delete')"
          />

          <component
            v-else-if="selectedName === 'DialogCard'"
            :is="selectedComponent"
          >
            <div class="astro-title">
              <v-icon class="mr-2">mdi-telescope</v-icon>
              {{ $t('elementsCatalog.astroConditions') }}
            </div>
            <div class="astro-score">
              {{ $t('elementsCatalog.astroScorePoor') }} · 1/100
            </div>
            <div class="astro-note">
              {{ $t('elementsCatalog.astroNoteClouds') }}
            </div>
          </component>

          <component
            v-else-if="selectedName === 'CardType1'"
            :is="selectedComponent"
            :title="$t('elementsCatalog.cardType1Title')"
            :description="$t('elementsCatalog.cardType1Description')"
            icon="mdi-telescope"
          />

          <component
            v-else-if="selectedName === 'CardType2'"
            :is="selectedComponent"
            :title="$t('elementsCatalog.cardType2Title')"
            :description="$t('elementsCatalog.cardType2Description')"
            icon="mdi-image-multiple-outline"
            :links="[{ label: $t('elementsCatalog.sampleLink'), href: '/elements' }]"
          />

          <div v-else-if="selectedName === 'Select' || selectedName === 'AutocompleteSelect'" class="preview-control">
            <component
              :is="selectedComponent"
              v-model="selectValue"
              :label="$t('elementsCatalog.object')"
              :items="selectItems"
              item-title="title"
              item-value="value"
              clearable
            />
          </div>

          <div v-else-if="selectedName === 'Slider'" class="preview-control">
            <component :is="selectedComponent" v-model="sliderValue" :label="$t('elementsCatalog.transparency')" :min="0" :max="100" />
          </div>

          <div v-else-if="selectedName === 'Switch'" class="preview-control">
            <component :is="selectedComponent" v-model="switchValue" :label="$t('elementsCatalog.enableSetting')" />
          </div>

          <component v-else-if="selectedName === 'Hover'" :is="selectedComponent" :text="$t('elementsCatalog.hoverTooltip')">
            <v-btn variant="tonal">{{ $t('elementsCatalog.hoverAction') }}</v-btn>
          </component>

          <component v-else-if="selectedName === 'NotificationToast'" ref="toastRef" :is="selectedComponent" />

          <component v-else :is="selectedComponent" />
        </div>
      </section>

      <section class="elements-view__api">
        <h2>{{ $t('elementsCatalog.usage') }}</h2>
        <p>{{ $t('elementsCatalog.sourceDescription') }} <code>components/elements/{{ selectedName }}.vue</code>. {{ $t('elementsCatalog.apiDescription') }}</p>
      </section>
    </template>

    <section v-else class="elements-view__not-found">
      <v-icon icon="mdi-puzzle-remove-outline" size="32" />
      <p>{{ $t('elementsCatalog.notFound', { name: route.params.element }) }}</p>
      <v-btn :to="'/elements'" variant="tonal">{{ $t('elementsCatalog.backToCatalog') }}</v-btn>
    </section>
  </v-container>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'

const route = useRoute()
const { t, te, locale } = useI18n()
const componentModules = import.meta.glob('../components/elements/*.vue', { eager: true })

const elements = computed(() => Object.entries(componentModules)
  .map(([path, module]) => {
    const name = path.split('/').pop().replace(/\.vue$/, '')
    const descriptionKey = `elementsCatalog.components.${name}`
    return {
      name,
      component: module.default,
      description: te(descriptionKey) ? t(descriptionKey) : t('elementsCatalog.genericComponent')
    }
  })
  .sort((a, b) => a.name.localeCompare(b.name, locale.value)))

const selectedName = computed(() => String(route.params.element || ''))
const selectedEntry = computed(() => elements.value.find((element) => element.name === selectedName.value))
const selectedComponent = computed(() => selectedEntry.value?.component)
const isDialogPreview = computed(() => ['DialogWindow', 'ConfirmDeleteDialog'].includes(selectedName.value))
const previewOpen = ref(true)
const selectValue = ref(null)
const sliderValue = ref(65)
const switchValue = ref(true)
const selectItems = computed(() => [
  { title: t('elementsCatalog.objectOptions.orion'), value: 'm42' },
  { title: t('elementsCatalog.objectOptions.andromeda'), value: 'm31' },
  { title: t('elementsCatalog.objectOptions.pleiades'), value: 'm45' }
])
const toastRef = ref(null)

watch(selectedName, () => {
  previewOpen.value = true
})
</script>

<style scoped>
.elements-view {
  max-width: 1120px;
  color: var(--astro-text);
}

.elements-view__intro,
.elements-view__api,
.elements-view__preview,
.elements-view__not-found {
  border: 1px solid var(--astro-card-border);
  border-radius: 14px;
  background: var(--astro-card-bg);
  box-shadow: 0 12px 32px rgba(35, 42, 58, 0.08);
}

.elements-view__intro {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 28px;
}

.elements-view__eyebrow {
  margin-bottom: 6px;
  color: rgb(var(--v-theme-primary));
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.elements-view h1 {
  margin: 0;
  font-size: clamp(1.7rem, 4vw, 2.3rem);
  font-weight: 500;
  letter-spacing: -0.04em;
}

.elements-view__intro p,
.elements-view__preview-heading p,
.elements-view__api p {
  margin: 8px 0 0;
  color: var(--astro-muted);
}

.elements-view__catalog {
  display: flex !important;
  flex-direction: column;
  align-items: stretch;
  gap: 14px;
  margin-top: 22px;
}

.elements-view__item {
  display: grid !important;
  min-width: 0;
  grid-template-columns: 42px minmax(0, 1fr) 20px;
  align-items: center;
  gap: 14px;
  padding: 16px;
  border: 1px solid var(--astro-card-border);
  border-radius: 12px;
  background: var(--astro-card-bg);
  color: var(--astro-text);
  text-decoration: none;
  transition: border-color 160ms ease, transform 160ms ease, box-shadow 160ms ease;
}

.elements-view__item:hover {
  transform: translateY(-2px);
  border-color: rgba(var(--v-theme-primary), 0.5);
  box-shadow: 0 12px 28px rgba(38, 54, 92, 0.12);
}

.elements-view__item-icon {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  border-radius: 11px;
  background: rgba(var(--v-theme-primary), 0.13);
  color: rgb(var(--v-theme-primary));
}

.elements-view__item-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.elements-view__item-copy strong {
  font-weight: 650;
}

.elements-view__item-copy small {
  color: var(--astro-muted);
  line-height: 1.35;
}

.elements-view__item-arrow {
  color: var(--astro-muted);
}

.elements-view__preview,
.elements-view__api {
  margin-top: 22px;
  padding: 24px 28px;
}

.elements-view__preview-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 18px;
}

.elements-view__preview h2,
.elements-view__api h2 {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
}

.elements-view__preview-heading p {
  font-size: 0.9rem;
}

.elements-view__stage {
  display: flex;
  min-height: 190px;
  align-items: center;
  justify-content: center;
  padding: 30px;
  border: 1px dashed var(--astro-card-border);
  border-radius: 12px;
  background: rgba(var(--v-theme-on-surface), 0.025);
}

.elements-view__stage--dialog {
  min-height: 110px;
}

.preview-control {
  width: min(100%, 460px);
}

.preview-fields {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 16px;
}

.preview-fields > :last-child {
  grid-column: 1 / -1;
}

.astro-title {
  display: flex;
  align-items: center;
  font-size: 16px;
  color: var(--astro-muted);
}

.astro-score {
  margin-top: 8px;
  color: var(--astro-text);
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.03em;
}

.astro-note {
  max-width: 760px;
  margin-top: 6px;
  color: var(--astro-muted);
}

.elements-view__api code {
  color: rgb(var(--v-theme-primary));
  overflow-wrap: anywhere;
}

.elements-view__not-found {
  display: grid;
  justify-items: center;
  gap: 12px;
  margin-top: 22px;
  padding: 36px;
  color: var(--astro-muted);
}

@media (max-width: 700px) {
  .elements-view__intro,
  .elements-view__preview-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .elements-view__preview,
  .elements-view__api {
    padding: 20px;
  }

  .elements-view__stage {
    padding: 18px;
  }

  .preview-fields {
    grid-template-columns: 1fr;
  }

  .preview-fields > :last-child {
    grid-column: auto;
  }
}
</style>
