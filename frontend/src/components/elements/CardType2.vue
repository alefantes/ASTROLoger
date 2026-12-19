<template>
  <article class="card-type-2">
    <div class="card-type-2__heading">
      <span class="card-type-2__icon">
        <slot name="icon">
          <v-icon :icon="icon" />
        </slot>
      </span>

      <div class="card-type-2__content">
        <strong class="card-type-2__title">
          <slot name="title">{{ title }}</slot>
        </strong>
        <p class="card-type-2__description">
          <slot name="description">{{ description }}</slot>
        </p>
      </div>
    </div>

    <div v-if="$slots.links || links.length" class="card-type-2__links">
      <slot name="links">
        <a
          v-for="link in links"
          :key="link.href"
          :href="link.href"
          :target="link.target || target"
          :rel="link.rel || rel"
        >
          <v-icon :icon="link.icon" size="17" />
          {{ link.label }}
        </a>
      </slot>
    </div>
  </article>
</template>

<script setup>
defineProps({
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
  links: {
    type: Array,
    default: () => []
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
</script>

<style scoped>
.card-type-2 {
  padding: 16px;
  border: 1px solid rgba(var(--v-theme-primary), 0.22);
  border-radius: 12px;
  background: rgba(var(--v-theme-primary), 0.055);
  box-shadow: 0 10px 24px rgba(var(--v-theme-on-surface), 0.08);
}

.card-type-2__heading {
  display: flex;
  align-items: flex-start;
  gap: 13px;
}

.card-type-2__icon {
  display: inline-flex;
  flex: 0 0 42px;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 11px;
  color: rgb(var(--v-theme-primary));
  background: rgba(var(--v-theme-primary), 0.13);
}

.card-type-2__content {
  min-width: 0;
}

.card-type-2__title {
  display: block;
  margin-bottom: 3px;
  font-size: 1rem;
  font-weight: 600;
  line-height: 1.25;
}

.card-type-2__description {
  margin: 0;
  color: rgba(var(--v-theme-on-surface), 0.67);
  line-height: 1.35;
}

.card-type-2__links {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 18px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid rgba(var(--v-theme-primary), 0.14);
}

.card-type-2__links a {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: rgb(var(--v-theme-primary));
  font-size: 0.875rem;
  font-weight: 500;
  text-decoration: none;
}

.card-type-2__links a:hover {
  text-decoration: underline;
}
</style>
