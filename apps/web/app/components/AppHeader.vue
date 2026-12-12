<script setup lang="ts">
import { LOCALES } from '~/composables/useI18n'

const docsUrl = `${useRuntimeConfig().public.apiBase}/docs`
const { t, locale, setLocale } = useI18n()
</script>

<template>
  <header class="header">
    <NuxtLink to="/" class="brand" :aria-label="t('nav.home')">
      <LedgerlyMark class="mark" />
      <span>Ledgerly</span>
    </NuxtLink>

    <div class="right">
      <nav class="nav" :aria-label="t('nav.main')">
        <NuxtLink :to="{ path: '/', hash: '#playground' }" class="nav-link">
          {{ t('nav.accounts') }}
        </NuxtLink>
        <NuxtLink to="/docs" class="nav-link">{{ t('nav.docs') }}</NuxtLink>
        <a :href="docsUrl" class="nav-link" target="_blank" rel="noopener">{{ t('nav.apiDocs') }}</a>
        <a
          href="https://github.com/GuilhermeEsdras/ledgerly"
          class="nav-link"
          target="_blank"
          rel="noopener"
        >
          {{ t('nav.source') }}
        </a>
        <a href="https://lab.esdras.tech" class="nav-link lab">lab.esdras.tech</a>
      </nav>

      <div class="lang" role="group" :aria-label="t('nav.language')">
        <button
          v-for="item in LOCALES"
          :key="item.code"
          type="button"
          class="lang-option"
          :lang="item.code"
          :aria-pressed="locale === item.code"
          :title="item.label"
          @click="setLocale(item.code)"
        >
          {{ item.short }}
        </button>
      </div>
    </div>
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
  width: 34px;
  height: 34px;
  filter: drop-shadow(0 8px 16px rgba(139, 92, 246, 0.45));
}

.right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.lang {
  display: inline-flex;
  padding: 3px;
  border: 1px solid var(--hairline);
  border-radius: 999px;
  background: var(--surface);
}

.lang-option {
  min-width: 36px;
  padding: 4px 8px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--muted);
  font: 600 12px var(--mono);
  cursor: pointer;
  transition:
    color var(--duration-ui),
    background var(--duration-ui);
}

.lang-option[aria-pressed='true'] {
  background: var(--surface-strong);
  color: var(--text);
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
    color var(--duration-ui),
    background var(--duration-ui);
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

  .right {
    flex-direction: row-reverse;
    justify-content: space-between;
    width: 100%;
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
