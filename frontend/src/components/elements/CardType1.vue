<template>
  <component
    :is="tag"
    class="card-type-1"
    :href="href || undefined"
    :target="href ? target : undefined"
    :rel="href ? rel : undefined"
    :aria-label="ariaLabel"
  >
    <span class="card-type-1__icon">
      <slot name="icon">
        <v-icon :icon="icon" />
      </slot>
    </span>

    <span class="card-type-1__content">
      <strong class="card-type-1__title">
        <slot name="title">{{ title }}</slot>
      </strong>
      <small class="card-type-1__description">
        <slot name="description">{{ description }}</slot>
      </small>
    </span>

    <span class="card-type-1__trailing">
      <slot name="trailing">
        <v-icon
          v-if="href"
          icon="mdi-open-in-new"
          size="17"
          class="card-type-1__open"
        />
      </slot>
    </span>
  </component>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: {
    type: String,
    default: ''
  },
  description: {
    type: String,
    default: ''
  },
  icon: {
    type: String,
    default: ''
  },
  href: {
    type: String,
    default: ''
  },
  target: {
    type: String,
    default: '_blank'
  },
  rel: {
    type: String,
    default: 'noopener noreferrer'
  }
})

const tag = computed(() => props.href ? 'a' : 'article')
const ariaLabel = computed(() => props.href ? `${props.title}: ${props.description}` : undefined)
</script>

<style scoped>
.card-type-1 {
  display: grid;
  grid-template-columns: 42px minmax(0, var(--card-type-1-content-width, 220px)) minmax(17px, 1fr);
  align-items: center;
  gap: 12px;
  min-height: 82px;
  padding: 14px;
  color: inherit;
  text-decoration: none;
  border: 1px solid rgba(var(--v-theme-primary), 0.22);
  border-radius: 12px;
  background: rgba(var(--v-theme-primary), 0.055);
  box-shadow: 0 10px 24px rgba(38, 54, 92, 0.08);
  transition: border-color 160ms ease, box-shadow 160ms ease, transform 160ms ease;
}

.card-type-1[href]:hover {
  border-color: rgba(var(--v-theme-primary), 0.58);
  box-shadow: 0 14px 30px rgba(38, 54, 92, 0.16);
  transform: translateY(-2px);
}

.card-type-1__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 11px;
  color: rgb(var(--v-theme-primary));
  background: rgba(var(--v-theme-primary), 0.13);
}

.card-type-1__content {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 3px;
}

.card-type-1__title {
  font-size: 1rem;
  font-weight: 700;
  line-height: 1.25;
}

.card-type-1__description {
  color: rgba(var(--v-theme-on-surface), 0.67);
  font-size: 0.8rem;
  line-height: 1.35;
  white-space: pre-line;
}

.card-type-1__open {
  justify-self: end;
  color: rgba(var(--v-theme-on-surface), 0.48);
}

.card-type-1__trailing {
  display: inline-flex;
  justify-self: end;
  align-items: center;
}
</style>
