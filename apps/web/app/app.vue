<script setup lang="ts">
const { t, locale } = useI18n()

useHead({
  htmlAttrs: { lang: locale },
  title: () => t('meta.title'),
  meta: [
    { name: 'description', content: () => t('meta.description') },
    { property: 'og:title', content: () => t('meta.title') },
    { property: 'og:description', content: () => t('meta.description') },
  ],
})
</script>

<template>
  <div class="shell">
    <AppHeader />
    <NuxtPage />
    <footer class="footer">
      <p>
        {{ t('footer.by') }}
        <a href="https://dev.esdras.tech" target="_blank" rel="noopener">Guilherme Esdras</a>.
        {{ t('footer.demo') }}
      </p>
    </footer>
    <ToastStack />
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.footer {
  margin-top: auto;
  padding: 40px 24px;
  color: var(--faint);
  font-size: 13px;
  text-align: center;
}
</style>
