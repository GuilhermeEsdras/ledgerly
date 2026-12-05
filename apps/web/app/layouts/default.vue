<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <div class="shell">
    <a href="#main" class="skip-link">{{ t('nav.skip') }}</a>
    <AppHeader />
    <slot />
    <footer class="footer">
      <p>
        {{ t('footer.by') }}
        <a href="https://developer.esdras.tech" target="_blank" rel="noopener">Guilherme Esdras</a>.
        {{ t('footer.demo') }}
      </p>
    </footer>
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  min-height: 100dvh;
}

.footer {
  margin-top: auto;
  padding: 40px 24px;
  color: var(--faint);
  font-size: var(--text-sm);
  text-align: center;
}
</style>
