<script setup lang="ts">
import { ApiError } from '~/composables/useLedgerlyApi'

const api = useLedgerlyApi()
const router = useRouter()
const { show } = useToasts()
const { t } = useI18n()
const { accounts, loaded, load, remember } = useMyAccounts()

type ApiStatus = 'checking' | 'waking' | 'online' | 'offline'
const apiStatus = ref<ApiStatus>('checking')
const ownerName = ref('')
const creating = ref(false)
const seeding = ref(false)

// A serverless function and a database that scales to zero can take a few seconds to answer the
// first request after a quiet period, so one failed check isn't enough to call the API down.
const HEALTH_RETRY_DELAYS_MS = [1500, 4000]

async function checkApi() {
  apiStatus.value = 'checking'
  for (let attempt = 0; ; attempt++) {
    try {
      await api.health()
      apiStatus.value = 'online'
      return
    } catch {
      const delay = HEALTH_RETRY_DELAYS_MS[attempt]
      if (delay === undefined) break
      apiStatus.value = 'waking'
      await new Promise((resolve) => setTimeout(resolve, delay))
    }
  }
  apiStatus.value = 'offline'
}

onMounted(() => {
  load()
  checkApi()
})

function errorMessage(error: unknown): string | undefined {
  return error instanceof ApiError ? error.localizedMessage(t) : undefined
}

async function createAccount() {
  const name = ownerName.value.trim()
  if (!name || creating.value) return
  creating.value = true
  try {
    const { data } = await api.createAccount(name)
    remember(data)
    show({ kind: 'success', title: t('home.opened', { name: data.owner_name }) })
    await router.push(`/accounts/${data.id}`)
  } catch (error) {
    show({ kind: 'error', title: t('home.openFailed'), message: errorMessage(error) })
  } finally {
    creating.value = false
  }
}

/** Two accounts with some history, so a visitor can try transfers right away. */
async function createDemoAccounts() {
  if (seeding.value) return
  seeding.value = true
  try {
    const { data: ada } = await api.createAccount('Ada Lovelace')
    const { data: grace } = await api.createAccount('Grace Hopper')
    const salary = t('home.demoSalary')
    await api.deposit(ada.id, { amount_cents: 250_000, description: salary }, crypto.randomUUID())
    await api.deposit(grace.id, { amount_cents: 120_000, description: salary }, crypto.randomUUID())
    await api.withdraw(
      ada.id,
      { amount_cents: 4_250, description: t('home.demoGroceries') },
      crypto.randomUUID(),
    )
    await api.transfer(
      {
        from_account_id: ada.id,
        to_account_id: grace.id,
        amount_cents: 18_000,
        description: t('home.demoDinner'),
      },
      crypto.randomUUID(),
    )
    remember(grace)
    remember(ada)
    show({ kind: 'success', title: t('home.demoReady'), message: t('home.demoReadyText') })
    await router.push(`/accounts/${ada.id}`)
  } catch (error) {
    show({ kind: 'error', title: t('home.demoFailed'), message: errorMessage(error) })
  } finally {
    seeding.value = false
  }
}

const features = computed(() => [
  { title: t('home.features.centsTitle'), text: t('home.features.centsText') },
  { title: t('home.features.lockTitle'), text: t('home.features.lockText') },
  { title: t('home.features.idempotencyTitle'), text: t('home.features.idempotencyText') },
])
</script>

<template>
  <main class="page">
    <section class="hero">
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

      <form class="card create" @submit.prevent="createAccount">
        <div class="field grow">
          <label class="label" for="owner">{{ t('home.newAccount') }}</label>
          <input
            id="owner"
            v-model="ownerName"
            class="input"
            maxlength="60"
            :placeholder="t('home.holderPlaceholder')"
            autocomplete="off"
          >
        </div>
        <button class="btn btn-primary" type="submit" :disabled="creating || !ownerName.trim()">
          <span v-if="creating" class="spinner" aria-hidden="true" />
          {{ t('home.open') }}
        </button>
      </form>

      <div v-if="loaded && accounts.length" class="grid">
        <AccountTile
          v-for="(account, index) in accounts"
          :key="account.id"
          :account="account"
          :index="index"
        />
      </div>
      <p v-else-if="loaded" class="empty muted">{{ t('home.empty') }}</p>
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
  max-width: 820px;
  padding: 48px 0 56px;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border: 1px solid var(--hairline);
  border-radius: 999px;
  color: var(--muted);
  font-size: 13px;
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
  font-size: 12px;
  cursor: pointer;
}

.retry:hover {
  border-color: rgba(255, 255, 255, 0.3);
}

h1 {
  margin: 22px 0 18px;
  font-size: clamp(40px, 7vw, 72px);
  font-weight: 700;
  letter-spacing: -0.045em;
  line-height: 1.02;
}

.lead {
  max-width: 620px;
  color: var(--muted);
  font-size: clamp(16px, 2vw, 18px);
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
  gap: 4px;
  padding: 16px;
}

.feature span {
  color: var(--muted);
  font-size: 14px;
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
  font-size: 24px;
}

.accounts-head .hint {
  max-width: 520px;
}

.create {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  padding: 16px;
  margin-bottom: 16px;
}

.grow {
  flex: 1;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 12px;
}

.empty {
  padding: 24px 0;
}

@media (max-width: 760px) {
  .features {
    grid-template-columns: 1fr;
  }

  .create {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
