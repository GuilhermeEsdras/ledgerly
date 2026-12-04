<template>
  <div class="shell">
    <AppHeader />
    <NuxtPage />
    <footer class="footer">
      <p>
        A portfolio project by
        <a href="https://dev.esdras.tech" target="_blank" rel="noopener">Guilherme Esdras</a>.
        Demo money only: no real payments.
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
