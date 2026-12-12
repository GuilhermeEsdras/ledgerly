<script setup lang="ts">
import { useDemoAccounts } from '~/features/demo/useDemoAccounts'
import { useAccountBalances } from '~/features/accounts/useAccountBalances'
import { useApiHealth } from '~/features/accounts/useApiHealth'
import { useMyAccounts } from '~/features/accounts/useMyAccounts'
import { useOpenAccount } from '~/features/accounts/useOpenAccount'
import type { MessageKey } from '~/locales/types'
import { API_LIMITS } from '~/types/api-contract'

const SOURCE_URL = 'https://github.com/GuilhermeEsdras/ledgerly'
const apiDocsUrl = `${useRuntimeConfig().public.apiBase}/docs`

const { t } = useI18n()
const { status: apiStatus, check: checkApi } = useApiHealth()
const { accounts, loaded, load } = useMyAccounts()
const { stateOf } = useAccountBalances(accounts)
const { creating, open } = useOpenAccount()
const { seeding, create: createDemoAccounts } = useDemoAccounts()
const ownerName = ref('')

onMounted(() => {
  load()
  checkApi()
})

const FEATURES = ['idempotency', 'ledger', 'lock'] as const
const USE_CASES = ['credits', 'marketplace', 'points'] as const
const key = (path: string) => path as MessageKey
</script>

<template>
  <main id="main" class="page">
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero-copy">
        <p class="eyebrow rise">{{ t('home.eyebrow') }}</p>
        <h1 id="hero-title" class="rise" style="--i: 1">
          {{ t('home.titleStart') }}<br >
          <span class="gradient-text">{{ t('home.titleAccent') }}</span>
        </h1>
        <p class="lead rise" style="--i: 2">{{ t('home.lead') }}</p>
        <div class="ctas rise" style="--i: 3">
          <button
            type="button"
            class="btn btn-primary btn-lg"
            :disabled="seeding"
            @click="createDemoAccounts"
          >
            <span v-if="seeding" class="spinner" aria-hidden="true" />
            {{ seeding ? t('home.creating') : t('home.ctaPrimary') }}
          </button>
          <a :href="apiDocsUrl" class="btn btn-lg" target="_blank" rel="noopener">
            {{ t('home.ctaSecondary') }} →
          </a>
        </div>
      </div>

      <CodeSample class="hero-code rise" style="--i: 3" />

      <ul class="features">
        <li
          v-for="(feature, index) in FEATURES"
          :key="feature"
          class="card feature rise"
          :style="{ '--i': index + 4 }"
        >
          <strong>{{ t(key(`home.features.${feature}Title`)) }}</strong>
          <span>{{ t(key(`home.features.${feature}Text`)) }}</span>
        </li>
      </ul>
    </section>

    <section class="section" aria-labelledby="cases-title">
      <p class="eyebrow">{{ t('home.useCases.eyebrow') }}</p>
      <h2 id="cases-title" class="section-title">{{ t('home.useCases.title') }}</h2>
      <p class="section-lead">{{ t('home.useCases.lead') }}</p>
      <ul class="cases">
        <li v-for="item in USE_CASES" :key="item" class="card case">
          <h3>{{ t(key(`home.useCases.${item}Title`)) }}</h3>
          <p class="muted">{{ t(key(`home.useCases.${item}Text`)) }}</p>
        </li>
      </ul>
    </section>

    <section id="playground" class="section accounts" aria-labelledby="accounts-title">
      <div class="accounts-head">
        <div>
          <div class="title-row">
            <h2 id="accounts-title" class="section-title">{{ t('home.playgroundTitle') }}</h2>
            <p
              class="status"
              :class="{ online: apiStatus === 'online', offline: apiStatus === 'offline' }"
              role="status"
            >
              <span class="dot" aria-hidden="true" />
              {{ t(`status.${apiStatus}`) }}
              <button v-if="apiStatus === 'offline'" type="button" class="retry" @click="checkApi">
                {{ t('status.retry') }}
              </button>
            </p>
          </div>
          <p class="section-lead">{{ t('home.playgroundLead') }}</p>
          <p class="hint">{{ t('home.accountsHint') }}</p>
        </div>
        <button type="button" class="btn" :disabled="seeding" @click="createDemoAccounts">
          <span v-if="seeding" class="spinner" aria-hidden="true" />
          {{ seeding ? t('home.creating') : t('home.demo') }}
        </button>
      </div>

      <form class="card create" @submit.prevent="open(ownerName)">
        <div class="field grow">
          <label class="label" for="owner">{{ t('home.newAccount') }}</label>
          <input
            id="owner"
            v-model="ownerName"
            class="input"
            :maxlength="API_LIMITS.ownerNameMaxLength"
            :placeholder="t('home.holderPlaceholder')"
            autocomplete="off"
          >
        </div>
        <button class="btn btn-primary" type="submit" :disabled="creating || !ownerName.trim()">
          <span v-if="creating" class="spinner" aria-hidden="true" />
          {{ t('home.open') }}
        </button>
      </form>

      <div v-if="!loaded" class="grid" aria-hidden="true">
        <div v-for="n in 2" :key="n" class="skeleton card-skeleton" />
      </div>
      <div v-else-if="accounts.length" class="grid">
        <AccountCard
          v-for="(account, index) in accounts"
          :key="account.id"
          :account="account"
          :state="stateOf(account.id)"
          :index="index"
        />
      </div>
      <p v-else class="empty muted">{{ t('home.empty') }}</p>
    </section>

    <section class="section stack-section" aria-labelledby="stack-title">
      <div class="stack-copy">
        <p class="eyebrow">{{ t('tech.eyebrow') }}</p>
        <h2 id="stack-title" class="section-title">{{ t('tech.title') }}</h2>
        <p class="section-lead">
          {{ t('tech.lead') }}
          <NuxtLink to="/docs" class="text-link">{{ t('tech.cta') }} →</NuxtLink>
        </p>
        <div class="card open-source">
          <h3>{{ t('home.openSource.title') }}</h3>
          <p class="muted">{{ t('home.openSource.text') }}</p>
          <a :href="SOURCE_URL" class="btn btn-sm" target="_blank" rel="noopener">
            {{ t('home.openSource.cta') }} →
          </a>
        </div>
      </div>
      <TechMarquee />
    </section>
  </main>
</template>

<style scoped>
.page {
  width: 100%;
  max-width: 1180px;
  margin: 0 auto;
  padding: 24px 24px 0;
}

/* ── Hero ── */

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
  gap: clamp(24px, 4vw, 48px);
  align-items: center;
  padding: clamp(24px, 5vw, 48px) 0 clamp(40px, 6vw, 72px);
}

h1 {
  margin: 18px 0 18px;
  font-size: var(--text-display);
  font-weight: 700;
  letter-spacing: -0.045em;
  line-height: 1.02;
}

.lead {
  max-width: 620px;
  color: var(--muted);
  font-size: var(--text-lg);
}

.ctas {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 28px;
}

.btn-lg {
  min-height: 50px;
  padding: 0 24px;
}

.features {
  display: grid;
  grid-column: 1 / -1;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 8px 0 0;
  padding: 0;
  list-style: none;
}

.feature {
  display: grid;
  align-content: start;
  gap: 4px;
  padding: 18px;
}

.feature span {
  color: var(--muted);
  font-size: var(--text-sm);
}

/* ── Sections ── */

.section {
  padding: clamp(32px, 5vw, 56px) 0;
  border-top: 1px solid var(--hairline);
}

.section-title {
  margin: 8px 0 8px;
  font-size: var(--text-2xl);
}

.section-lead {
  max-width: 640px;
  color: var(--muted);
}

.cases {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 24px 0 0;
  padding: 0;
  list-style: none;
}

.case {
  display: grid;
  align-content: start;
  gap: 8px;
  padding: 20px;
}

.case h3 {
  font-size: var(--text-lg);
}

.case p {
  font-size: var(--text-sm);
}

/* ── Playground ── */

.accounts-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.accounts-head .section-lead {
  margin-bottom: 6px;
}

.accounts-head .hint {
  max-width: 640px;
}

.title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 4px 10px;
  border: 1px solid var(--hairline);
  border-radius: 999px;
  background: rgba(7, 8, 13, 0.5);
  color: var(--muted);
  font-size: var(--text-xs);
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--faint);
}

.online .dot {
  background: var(--in);
  box-shadow: 0 0 10px var(--in);
}

.offline .dot {
  background: var(--out);
}

.retry {
  margin-left: 4px;
  padding: 2px 10px;
  border: 1px solid var(--hairline-strong);
  border-radius: 999px;
  background: transparent;
  color: var(--text);
  font: inherit;
  cursor: pointer;
}

.create {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  padding: 16px;
  margin-bottom: 20px;
}

.grow {
  flex: 1;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr));
  gap: 20px;
}

.card-skeleton {
  aspect-ratio: 1.586;
  border-radius: 18px;
}

.empty {
  padding: 24px 0;
}

/* ── Stack and open source ── */

.stack-section {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: clamp(24px, 4vw, 56px);
  align-items: center;
}

.stack-copy {
  display: grid;
  gap: 8px;
}

.text-link {
  color: var(--violet-soft);
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
}

.text-link:hover {
  color: var(--text);
}

.open-source {
  display: grid;
  justify-items: start;
  gap: 8px;
  margin-top: 16px;
  padding: 20px;
}

.open-source h3 {
  font-size: var(--text-lg);
}

.open-source p {
  font-size: var(--text-sm);
}

.open-source .btn {
  margin-top: 4px;
}

@media (max-width: 960px) {
  .hero,
  .stack-section {
    grid-template-columns: 1fr;
  }

  .features,
  .cases {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .create {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
