<template>
  <article
    class="dialog-card"
    :class="{ 'dialog-card--hover-effect': hoverEffect }"
  >
    <slot />
  </article>
</template>

<script setup>
defineProps({
  hoverEffect: {
    type: Boolean,
    default: false
  }
})
</script>

<style scoped>
.dialog-card {
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  min-height: 0;
  border-radius: 10px;
  padding: 24px;
  overflow: hidden;
  position: relative;
}

.v-theme--light .dialog-card {
  background: var(--astro-card-bg);
  color: var(--astro-text);
  border: 1px solid var(--astro-card-border);
  box-shadow: 0 12px 32px rgba(35, 42, 58, 0.09);
}

.v-theme--dark .dialog-card {
  background: var(--astro-card-bg);
  color: var(--astro-text);
  border: 1px solid var(--astro-card-border);
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.22);
}

.dialog-card--hover-effect {
  transition: background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}

.dialog-card--hover-effect:hover {
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.76),
    rgba(255, 246, 226, 0.86)
  );
  border-color: rgba(209, 172, 105, 0.26);
  box-shadow: 0 16px 38px rgba(35, 42, 58, 0.13);
}

.v-theme--dark .dialog-card--hover-effect:hover {
  background: linear-gradient(
    135deg,
    rgba(72, 65, 58, 0.82),
    rgba(38, 44, 61, 0.92)
  );
  border-color: rgba(221, 183, 122, 0.20);
  box-shadow: 0 20px 52px rgba(0, 0, 0, 0.28);
}
</style>
