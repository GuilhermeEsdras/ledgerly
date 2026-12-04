<script setup lang="ts">
import type { CompletedAction } from '~/components/ActionPanel.vue'
import { type Account, ApiError } from '~/composables/useWalletApi'
import type { Transaction } from '~/utils/statement'

const route = useRoute()
const router = useRouter()
const api = useWalletApi()
const { show } = useToasts()
const { load, remember, forget } = useMyAccounts()
const log = useRequestLog()

const accountId = computed(() => String(route.params.id))
const account = ref<Account | null>(null)
const transactions = ref<Transaction[]>([])
const nextCursor = ref<number | null>(null)
// 404 is an unknown account; 422 means the id in the link isn't a valid UUID.
function isMissingAccount(error: unknown) {
  return error instanceof ApiError && (error.status === 404 || error.status === 422)
}

const status = ref<'loading' | 'ready' | 'not-found' | 'error'>('loading')
const loadingMore = ref(false)
const demoBusy = ref(false)
const lastWrite = ref<CompletedAction | null>(null)

useHead(() => ({
  title: account.value ? `${account.value.owner_name} · Mini Wallet` : 'Account · Mini Wallet',
}))

async function loadAccount() {
  status.value = 'loading'
  try {
    const [{ data: found }, { data: page }] = await Promise.all([
      api.getAccount(accountId.value),
      api.listTransactions(accountId.value),
    ])
    account.value = found
    transactions.value = page.items
    nextCursor.value = page.next_cursor ?? null
    remember(found)
    status.value = 'ready'
  } catch (error) {
    status.value = isMissingAccount(error) ? 'not-found' : 'error'
  }
}

/** Refresh the balance and add only the transactions that are new since the last load. */
async function refresh() {
  const [{ data: found }, { data: page }] = await Promise.all([
    api.getAccount(accountId.value),
    api.listTransactions(accountId.value),
  ])
  account.value = found
  const newestId = transactions.value[0]?.id ?? 0
  transactions.value = [...page.items.filter((item) => item.id > newestId), ...transactions.value]
}

async function loadMore() {
  if (nextCursor.value === null || loadingMore.value) return
  loadingMore.value = true
  try {
    const { data } = await api.listTransactions(accountId.value, { before: nextCursor.value })
    transactions.value = [...transactions.value, ...data.items]
    nextCursor.value = data.next_cursor ?? null
  } catch {
    show({ kind: 'error', title: 'Could not load older transactions' })
  } finally {
    loadingMore.value = false
  }
}

async function onCompleted(action: CompletedAction) {
  lastWrite.value = action
  await refresh()
}

/** Re-send the last successful write with the same Idempotency-Key. */
async function replayLastWrite() {
  const action = lastWrite.value
  if (!action || demoBusy.value) return
  demoBusy.value = true
  const before = account.value?.balance_cents
  try {
    const body = { amount_cents: action.amountCents, description: action.description }
    const key = action.idempotencyKey
    const result =
      action.kind === 'deposit'
        ? await api.deposit(accountId.value, body, key)
        : action.kind === 'withdrawal'
          ? await api.withdraw(accountId.value, body, key)
          : await api.transfer(
              { ...body, from_account_id: accountId.value, to_account_id: action.toAccountId! },
              key,
            )
    await refresh()
    const unchanged = account.value?.balance_cents === before
    show({
      kind: result.replayed && unchanged ? 'success' : 'info',
      title: result.replayed ? 'Replayed, not repeated' : 'Request ran again',
      message: result.replayed
        ? `Same key ${key.slice(0, 8)}: the API returned the stored response. Balance unchanged.`
        : undefined,
    })
  } catch (error) {
    show({
      kind: 'error',
      title: 'Replay failed',
      message: error instanceof ApiError ? error.message : undefined,
    })
  } finally {
    demoBusy.value = false
  }
}

/** Fire two withdrawals of the whole balance at once. Row locking lets only one through. */
async function raceWithdrawals() {
  if (!account.value || demoBusy.value) return
  const balance = account.value.balance_cents
  if (balance === 0) {
    show({ kind: 'info', title: 'Deposit something first', message: 'The race needs a balance.' })
    return
  }
  demoBusy.value = true
  try {
    const body = { amount_cents: balance, description: 'Race demo' }
    const results = await Promise.allSettled([
      api.withdraw(accountId.value, body, crypto.randomUUID()),
      api.withdraw(accountId.value, body, crypto.randomUUID()),
    ])
    const won = results.filter((result) => result.status === 'fulfilled').length
    await refresh()
    show({
      kind: won === 1 ? 'success' : 'error',
      title: won === 1 ? 'One won, one was refused' : `${won} withdrawals went through`,
      message:
        won === 1
          ? `The second request waited for the lock, saw ${formatCents(0)} and got 409.`
          : undefined,
    })
  } finally {
    demoBusy.value = false
  }
}

function forgetAccount() {
  forget(accountId.value)
  show({ kind: 'info', title: 'Removed from this browser', message: 'The account still exists.' })
  router.push('/')
}

onMounted(() => {
  load()
  loadAccount()
})
watch(accountId, () => {
  lastWrite.value = null
  loadAccount()
})
</script>

<template>
  <main class="page">
    <div v-if="status === 'loading'" class="loading" aria-busy="true">
      <div class="skeleton" style="height: 28px; width: 220px" />
      <div class="layout">
        <div class="skeleton" style="height: 320px" />
        <div class="skeleton" style="height: 420px" />
      </div>
    </div>

    <section v-else-if="status === 'not-found'" class="card state">
      <h1>Account not found</h1>
      <p class="muted">This link doesn't match any account.</p>
      <div class="state-actions">
        <button type="button" class="btn" @click="forgetAccount">Remove from this browser</button>
        <NuxtLink to="/" class="btn btn-primary">Back to accounts</NuxtLink>
      </div>
    </section>

    <section v-else-if="status === 'error' || !account" class="card state">
      <h1>Couldn't load this account</h1>
      <p class="muted">The API didn't answer. It may be waking up; try again in a moment.</p>
      <div class="state-actions">
        <button type="button" class="btn btn-primary" @click="loadAccount">Try again</button>
      </div>
    </section>

    <template v-else>
      <header class="account-head rise">
        <div>
          <NuxtLink to="/" class="back">← All accounts</NuxtLink>
          <h1>{{ account.owner_name }}</h1>
          <p class="id mono">{{ account.id }}</p>
        </div>
        <div class="head-actions">
          <CopyButton :text="account.id" label="Copy account ID" />
          <button type="button" class="btn btn-sm btn-ghost" @click="forgetAccount">Forget</button>
        </div>
      </header>

      <div class="layout">
        <div class="column">
          <BalanceCard :account="account" :transactions="transactions" />
          <ActionPanel
            :account-id="account.id"
            :balance-cents="account.balance_cents"
            @completed="onCompleted"
          />
        </div>
        <div class="column">
          <StatementList
            :transactions="transactions"
            :has-more="nextCursor !== null"
            :loading-more="loadingMore"
            @load-more="loadMore"
          />
          <UnderTheHood
            :entries="log"
            :can-replay="lastWrite !== null"
            :busy="demoBusy"
            @replay="replayLastWrite"
            @race="raceWithdrawals"
          />
        </div>
      </div>
    </template>
  </main>
</template>

<style scoped>
.page {
  width: 100%;
  max-width: 1180px;
  margin: 0 auto;
  padding: 16px 24px 0;
}

.account-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
}

.back {
  color: var(--muted);
  font-size: 14px;
  text-decoration: none;
}

.back:hover {
  color: var(--text);
}

h1 {
  margin: 8px 0 4px;
  font-size: clamp(28px, 4vw, 36px);
}

.id {
  color: var(--faint);
  word-break: break-all;
}

.head-actions {
  display: flex;
  gap: 8px;
}

.layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}

.column {
  display: grid;
  gap: 16px;
}

.loading {
  display: grid;
  gap: 20px;
}

.state {
  max-width: 520px;
  margin: 48px auto;
  padding: 32px;
  text-align: center;
}

.state h1 {
  margin-bottom: 8px;
}

.state-actions {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 20px;
}

@media (max-width: 900px) {
  .layout {
    grid-template-columns: 1fr;
  }
}
</style>
