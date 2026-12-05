<script setup lang="ts">
import { useDemoAccounts } from '~/features/demo/useDemoAccounts'
import { useAccountBalances } from '~/features/accounts/useAccountBalances'
import { useApiHealth } from '~/features/accounts/useApiHealth'
import { useMyAccounts } from '~/features/accounts/useMyAccounts'
import { useOpenAccount } from '~/features/accounts/useOpenAccount'
import { API_LIMITS } from '~/types/api-contract'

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

const features = computed(() => [
  { title: t('home.features.centsTitle'), text: t('home.features.centsText') },
  { title: t('home.features.lockTitle'), text: t('home.features.lockText') },
  { title: t('home.features.idempotencyTitle'), text: t('home.features.idempotencyText') },
])
</script>

<template>
  <main id="main" class="page">
    <section class="hero">
      <div class="hero-copy">
        <p
          class="status rise"
          :class="{ online: apiStatus === 'online', offline: apiStatus === 'offline' }"
          role="status"
        >
          <span class="dot" aria-hidden="true" />
          {{ t(`status.${apiStatus}`) }}
          <button v-if="apiStatus === 'offline'" type="button" class="retry" @click="checkApi">
            {{ t('status.retry') }}
          </button>
        </p>
        <h1 class="rise" style="--i: 1">
          {{ t('home.titleStart') }}<br >
          <span class="gradient-text">{{ t('home.titleAccent') }}</span>
        </h1>
        <p class="lead rise" style="--i: 2">{{ t('home.lead') }}</p>
        <ul class="features">
          <li
            v-for="(feature, index) in features"
            :key="feature.title"
            class="card feature rise"
            :style="{ '--i': index + 3 }"
          >
            <strong>{{ feature.title }}</strong>
            <span>{{ feature.text }}</span>
          </li>
        </ul>
      </div>

      <aside class="stack rise" style="--i: 3" aria-labelledby="stack-title">
        <p class="eyebrow">{{ t('tech.eyebrow') }}</p>
        <h2 id="stack-title" class="stack-title">{{ t('tech.title') }}</h2>
        <TechMarquee />
        <p class="stack-lead">
          {{ t('tech.lead') }}
          <NuxtLink to="/docs" class="stack-link">{{ t('tech.cta') }} →</NuxtLink>
        </p>
      </aside>
    </section>

    <section class="accounts" aria-labelledby="accounts-title">
      <div class="accounts-head">
        <div>
          <h2 id="accounts-title">{{ t('home.accountsTitle') }}</h2>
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
  </main>
</template>

<style scoped>
.page {
  width: 100%;
  max-width: 1180px;
  margin: 0 auto;
  padding: 24px 24px 0;
}

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
  gap: clamp(24px, 4vw, 56px);
  align-items: center;
  padding: clamp(24px, 5vw, 48px) 0 clamp(40px, 6vw, 64px);
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border: 1px solid var(--hairline);
  border-radius: 999px;
  background: rgba(7, 8, 13, 0.5);
  color: var(--muted);
  font-size: var(--text-sm);
}

.dot {
  width: 8px;
  height: 8px;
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
  font-size: var(--text-xs);
  cursor: pointer;
}

h1 {
  margin: 22px 0 18px;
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

.features {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 36px 0 0;
  padding: 0;
  list-style: none;
}

.feature {
  display: grid;
  align-content: start;
  gap: 4px;
  padding: 16px;
}

.feature span {
  color: var(--muted);
  font-size: var(--text-sm);
}

.stack {
  display: grid;
  gap: 12px;
}

.stack-title {
  font-size: var(--text-xl);
}

.stack-lead {
  color: var(--muted);
  font-size: var(--text-sm);
}

.stack-link {
  color: var(--violet-soft);
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
}

.stack-link:hover {
  color: var(--text);
}

.accounts-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.accounts-head h2 {
  margin-bottom: 4px;
  font-size: var(--text-2xl);
}

.accounts-head .hint {
  max-width: 520px;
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

@media (max-width: 960px) {
  .hero {
    grid-template-columns: 1fr;
  }

  .features {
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
