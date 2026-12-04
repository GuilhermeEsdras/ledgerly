<script setup lang="ts">
const docsUrl = `${useRuntimeConfig().public.apiBase}/docs`
</script>

<template>
  <header class="header">
    <NuxtLink to="/" class="brand" aria-label="Mini Wallet, home">
      <span class="mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none">
          <path
            d="M4 7.5A2.5 2.5 0 0 1 6.5 5h11A2.5 2.5 0 0 1 20 7.5v9a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 16.5v-9Z"
            stroke="currentColor"
            stroke-width="1.8"
          />
          <path d="M15 12h5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
          <circle cx="15.5" cy="12" r="1.2" fill="currentColor" />
        </svg>
      </span>
      <span>Mini Wallet</span>
    </NuxtLink>

    <nav class="nav" aria-label="Main">
      <NuxtLink to="/" class="nav-link">Accounts</NuxtLink>
      <a :href="docsUrl" class="nav-link" target="_blank" rel="noopener">API docs</a>
      <a
        href="https://github.com/GuilhermeEsdras/mini-wallet"
        class="nav-link"
        target="_blank"
        rel="noopener"
      >
        Source
      </a>
      <a href="https://lab.esdras.tech" class="nav-link lab">lab.esdras.tech</a>
    </nav>
  </header>
</template>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  width: 100%;
  max-width: 1180px;
  margin: 0 auto;
  padding: 20px 24px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  letter-spacing: -0.01em;
  text-decoration: none;
}

.mark {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--violet), #3b82f6);
  box-shadow: 0 8px 24px -10px rgba(139, 92, 246, 0.9);
}

.nav {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 4px;
}

.nav-link {
  padding: 8px 12px;
  border-radius: 999px;
  color: var(--muted);
  font-size: 14px;
  text-decoration: none;
  transition:
    color 0.2s,
    background 0.2s;
}

.nav-link:hover,
.nav-link.router-link-exact-active {
  background: var(--surface-strong);
  color: var(--text);
}

.lab {
  font-family: var(--mono);
  font-size: 13px;
}

@media (max-width: 640px) {
  .header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    padding: 16px;
  }

  .nav {
    flex-wrap: nowrap;
    justify-content: flex-start;
    width: calc(100% + 32px);
    margin: 0 -16px;
    padding: 0 4px;
    overflow-x: auto;
    scrollbar-width: none;
  }

  .nav-link {
    flex: none;
  }
}
</style>
