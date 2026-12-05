<script setup lang="ts">
import type { CompletedAction } from '~/features/accounts/types'
import { useAccountDetail } from '~/features/accounts/useAccountDetail'
import { useMyAccounts } from '~/features/accounts/useMyAccounts'
import { useSafetyDemos } from '~/features/demo/useSafetyDemos'

const route = useRoute()
const router = useRouter()
const { show } = useToasts()
const { t } = useI18n()
const { load: loadSaved, forget } = useMyAccounts()
const { entries: log } = useRequestLog()

const accountId = computed(() => String(route.params.id))
const { account, transactions, nextCursor, status, loadingMore, load, refresh, loadMore } =
  useAccountDetail(accountId)
const demos = useSafetyDemos({ accountId, account, refresh })

useHead(() => ({
  title: `${account.value?.owner_name ?? t('account.pageTitle')} · Ledgerly`,
}))

async function onCompleted(action: CompletedAction) {
  demos.remember(action)
  await refresh()
}

function forgetAccount() {
  forget(accountId.value)
  show({ kind: 'info', title: t('account.removed'), message: t('account.removedText') })
  router.push('/')
}

onMounted(() => {
  loadSaved()
  load()
})
watch(accountId, () => {
  demos.remember(null)
  load()
})
</script>

<template>
  <main id="main" class="page">
    <!-- Same grid as the loaded page, so nothing jumps when the data arrives. -->
    <div v-if="status === 'loading'" class="loading" aria-busy="true" :aria-label="t('statement.loading')">
      <div class="account-head">
        <div class="head-skeleton">
          <div class="skeleton" style="height: 14px; width: 110px" />
          <div class="skeleton" style="height: 34px; width: min(260px, 70%)" />
          <div class="skeleton" style="height: 14px; width: min(320px, 90%)" />
        </div>
      </div>
      <div class="layout">
        <div class="column">
          <div class="card skeleton-card">
            <div class="skeleton" style="height: 12px; width: 120px" />
            <div class="skeleton" style="height: 48px; width: 220px" />
            <div class="skeleton" style="height: 110px" />
          </div>
          <div class="card skeleton-card">
            <div class="skeleton" style="height: 44px" />
            <div class="skeleton" style="height: 56px" />
            <div class="skeleton" style="height: 46px" />
          </div>
        </div>
        <div class="column">
          <div class="card skeleton-card">
            <div class="skeleton" style="height: 18px; width: 100px" />
            <div v-for="n in 5" :key="n" class="skeleton-row">
              <div class="skeleton" style="width: 38px; height: 38px; border-radius: 12px" />
              <div class="skeleton" style="height: 14px" />
              <div class="skeleton" style="height: 14px; width: 64px" />
            </div>
          </div>
        </div>
      </div>
    </div>

    <section v-else-if="status === 'not-found'" class="card state">
      <h1>{{ t('account.notFound') }}</h1>
      <p class="muted">{{ t('account.notFoundText') }}</p>
      <div class="state-actions">
        <button type="button" class="btn" @click="forgetAccount">
          {{ t('account.removeHere') }}
        </button>
        <NuxtLink to="/" class="btn btn-primary">{{ t('account.back') }}</NuxtLink>
      </div>
    </section>

    <section v-else-if="status === 'error' || !account" class="card state">
      <h1>{{ t('account.loadFailed') }}</h1>
      <p class="muted">{{ t('account.loadFailedText') }}</p>
      <div class="state-actions">
        <button type="button" class="btn btn-primary" @click="load">
          {{ t('account.retry') }}
        </button>
      </div>
    </section>

    <template v-else>
      <header class="account-head rise">
        <div>
          <NuxtLink to="/" class="back">{{ t('account.allAccounts') }}</NuxtLink>
          <h1>{{ account.owner_name }}</h1>
          <p class="id mono">{{ account.id }}</p>
        </div>
        <div class="head-actions">
          <CopyButton :text="account.id" :label="t('account.copyId')" />
          <button type="button" class="btn btn-sm btn-ghost" @click="forgetAccount">
            {{ t('account.forget') }}
          </button>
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
            :can-replay="demos.lastWrite.value !== null"
            :busy="demos.busy.value"
            @replay="demos.replayLastWrite"
            @race="demos.raceWithdrawals"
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
  font-size: var(--text-2xl);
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
}

.head-skeleton {
  display: grid;
  gap: 10px;
  width: 100%;
}

.skeleton-card {
  display: grid;
  gap: 16px;
  padding: 22px;
}

.skeleton-row {
  display: grid;
  grid-template-columns: 38px 1fr 64px;
  align-items: center;
  gap: 14px;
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
