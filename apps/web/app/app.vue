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
  <!-- A thin bar at the top while a route's code and data load; it uses the brand gradient. -->
  <NuxtLoadingIndicator color="linear-gradient(90deg, #8b5cf6, #38bdf8)" :height="2" />
  <BlackHoleBackground />
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
  <ToastStack />
</template>
