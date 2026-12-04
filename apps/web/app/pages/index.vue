<script setup lang="ts">
import { ApiError } from '~/composables/useWalletApi'

useHead({ title: 'Mini Wallet' })

const api = useWalletApi()
const router = useRouter()
const { show } = useToasts()
const { accounts, loaded, load, remember } = useMyAccounts()

const apiOnline = ref<boolean | null>(null)
const ownerName = ref('')
const creating = ref(false)
const seeding = ref(false)

onMounted(async () => {
  load()
  try {
    await api.health()
    apiOnline.value = true
  } catch {
    apiOnline.value = false
  }
})

async function createAccount() {
  const name = ownerName.value.trim()
  if (!name || creating.value) return
  creating.value = true
  try {
    const { data } = await api.createAccount(name)
    remember(data)
    show({ kind: 'success', title: `Account opened for ${data.owner_name}` })
    await router.push(`/accounts/${data.id}`)
  } catch (error) {
    show({
      kind: 'error',
      title: 'Could not open the account',
      message: error instanceof ApiError ? error.message : undefined,
    })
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
    await api.deposit(ada.id, { amount_cents: 250_000, description: 'Salary' }, crypto.randomUUID())
    await api.deposit(grace.id, { amount_cents: 120_000, description: 'Salary' }, crypto.randomUUID())
    await api.withdraw(ada.id, { amount_cents: 4_250, description: 'Groceries' }, crypto.randomUUID())
    await api.transfer(
      { from_account_id: ada.id, to_account_id: grace.id, amount_cents: 18_000, description: 'Dinner' },
      crypto.randomUUID(),
    )
    remember(grace)
    remember(ada)
    show({ kind: 'success', title: 'Demo accounts ready', message: 'Ada and Grace, with some history.' })
    await router.push(`/accounts/${ada.id}`)
  } catch (error) {
    show({
      kind: 'error',
      title: 'Could not create the demo accounts',
      message: error instanceof ApiError ? error.message : undefined,
    })
  } finally {
    seeding.value = false
  }
}

const FEATURES = [
  {
    title: 'Integer cents',
    text: 'Amounts never touch floating point, from the database to the screen.',
  },
  {
    title: 'Row locking',
    text: 'Two withdrawals at the same moment can’t both spend the same money.',
  },
  {
    title: 'Idempotent writes',
    text: 'Retrying a request after a timeout never charges twice.',
  },
]
</script>

<template>
  <main class="page">
    <section class="hero">
      <p class="status rise" :class="{ online: apiOnline, offline: apiOnline === false }">
        <span class="dot" aria-hidden="true" />
        {{ apiOnline === null ? 'Checking API…' : apiOnline ? 'API online' : 'API unreachable' }}
      </p>
      <h1 class="rise" style="--i: 1">
        A small wallet with<br >
        <span class="gradient-text">serious money rules.</span>
      </h1>
      <p class="lead rise" style="--i: 2">
        Open accounts, deposit, withdraw and transfer. Built with Nuxt, FastAPI and PostgreSQL to
        show what keeps balances correct when requests retry or arrive at the same time.
      </p>
      <ul class="features">
        <li
          v-for="(feature, index) in FEATURES"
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
          <h2 id="accounts-title">Your accounts</h2>
          <p class="hint">
            Saved in this browser. There's no sign-in yet: anyone with an account's link can use
            it, so keep it to demo money.
          </p>
        </div>
        <button type="button" class="btn" :disabled="seeding" @click="createDemoAccounts">
          <span v-if="seeding" class="spinner" aria-hidden="true" />
          {{ seeding ? 'Creating…' : 'Try with two demo accounts' }}
        </button>
      </div>

      <form class="card create" @submit.prevent="createAccount">
        <div class="field grow">
          <label class="label" for="owner">Open a new account</label>
          <input
            id="owner"
            v-model="ownerName"
            class="input"
            maxlength="60"
            placeholder="Account holder name"
            autocomplete="off"
          >
        </div>
        <button class="btn btn-primary" type="submit" :disabled="creating || !ownerName.trim()">
          <span v-if="creating" class="spinner" aria-hidden="true" />
          Open account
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
      <p v-else-if="loaded" class="empty muted">
        No accounts yet. Open one above, or start with the demo accounts.
      </p>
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
