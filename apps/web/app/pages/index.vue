<script setup lang="ts">
import type { paths } from '~/types/api'

// Response type comes from the API's OpenAPI schema (pnpm gen:api), not written by hand.
type HealthResponse =
  paths['/health']['get']['responses'][200]['content']['application/json']

const apiBase = useApiBase()
const { data: health, error } = await useFetch<HealthResponse>(`${apiBase}/health`)

const apiStatus = computed(() => {
  if (error.value) return { label: 'API unreachable', ok: false }
  if (health.value?.status === 'ok') return { label: 'API online', ok: true }
  return { label: 'Checking API…', ok: false }
})

const docsUrl = useRuntimeConfig().public.apiBase + '/docs'
</script>

<template>
  <main class="page">
    <p class="kicker">// work in progress</p>
    <h1>Mini Wallet</h1>
    <p class="lead">
      Accounts, deposits, withdrawals and transfers. Built with Nuxt and FastAPI, with
      amounts stored as integer cents.
    </p>

    <div class="status" :class="{ ok: apiStatus.ok }" role="status">
      <span class="dot" aria-hidden="true" />
      {{ apiStatus.label }}
    </div>

    <p class="links">
      <a :href="docsUrl">API docs (Swagger)</a>
      <span aria-hidden="true">·</span>
      <span class="muted">Sample balance: {{ formatCents(1234567) }}</span>
    </p>
  </main>
</template>

<style scoped>
.page {
  max-width: 640px;
  margin: 0 auto;
  padding: 96px 24px;
}

.kicker {
  margin: 0 0 8px;
  color: var(--accent-light);
  font-family: ui-monospace, 'SF Mono', Menlo, monospace;
  font-size: 14px;
}

h1 {
  margin: 0 0 12px;
  font-size: 44px;
  line-height: 1.1;
}

.lead {
  margin: 0 0 32px;
  color: var(--muted);
  font-size: 18px;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  background: var(--surface);
  font-size: 14px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--error);
}

.status.ok .dot {
  background: var(--ok);
}

.links {
  display: flex;
  gap: 8px;
  margin-top: 32px;
  font-size: 14px;
}

.muted {
  color: var(--muted);
}
</style>
