<script setup lang="ts">
import type { Transaction } from '~/shared/api/types'
import { groupByDay, signedAmount } from '~/utils/statement'
import { useMyAccounts } from '../useMyAccounts'

const props = defineProps<{
  transactions: Transaction[]
  hasMore: boolean
  loadingMore: boolean
}>()
defineEmits<{ loadMore: [] }>()

const { nameOf } = useMyAccounts()
const { t, intl, money } = useI18n()
const days = computed(() => groupByDay(props.transactions, new Date(), intl.value))

function detail(transaction: Transaction): string | null {
  if (transaction.counterparty_account_id) {
    const name = nameOf(transaction.counterparty_account_id)
    const who = name ?? transaction.counterparty_account_id.slice(0, 8)
    const direction = t(transaction.type === 'transfer_in' ? 'statement.from' : 'statement.to', {
      name: who,
    })
    return [direction, transaction.description].filter(Boolean).join(' · ')
  }
  return transaction.description
}

function time(value: string): string {
  return new Date(value).toLocaleTimeString(intl.value, { hour: 'numeric', minute: '2-digit' })
}
</script>

<template>
  <section class="card statement rise" style="--i: 2" aria-labelledby="statement-title">
    <header class="head">
      <h2 id="statement-title">{{ t('statement.title') }}</h2>
      <span class="hint">{{ t('statement.newestFirst') }}</span>
    </header>

    <div v-if="transactions.length === 0" class="empty">
      <p>{{ t('statement.empty') }}</p>
      <p class="hint">{{ t('statement.emptyHint') }}</p>
    </div>

    <div v-for="day in days" :key="day.key" class="day">
      <h3 class="day-label">{{ day.label }}</h3>
      <TransitionGroup tag="ul" name="row" class="rows">
        <li v-for="transaction in day.items" :key="transaction.id" class="row">
          <span
            class="icon"
            :class="signedAmount(transaction) > 0 ? 'in' : 'out'"
            aria-hidden="true"
          >
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none">
              <path
                v-if="signedAmount(transaction) > 0"
                d="M17 7 7 17m0 0h8m-8 0V9"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <path
                v-else
                d="M7 17 17 7m0 0H9m8 0v8"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </span>
          <div class="what">
            <p class="type">{{ t(`types.${transaction.type}`) }}</p>
            <p class="detail">
              {{ time(transaction.created_at) }}<template v-if="detail(transaction)">
                · {{ detail(transaction) }}</template
              >
            </p>
          </div>
          <div class="money">
            <p class="num value" :class="signedAmount(transaction) > 0 ? 'amount-in' : 'amount-out'">
              {{ signedAmount(transaction) > 0 ? '+' : '−'
              }}{{ money(transaction.amount_cents) }}
            </p>
            <p class="num after">{{ money(transaction.balance_after_cents) }}</p>
          </div>
        </li>
      </TransitionGroup>
    </div>

    <button
      v-if="hasMore"
      type="button"
      class="btn more"
      :disabled="loadingMore"
      @click="$emit('loadMore')"
    >
      <span v-if="loadingMore" class="spinner" aria-hidden="true" />
      {{ loadingMore ? t('statement.loading') : t('statement.loadOlder') }}
    </button>
  </section>
</template>

<style scoped>
.statement {
  padding: 22px;
}

.head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 8px;
}

.head h2 {
  font-size: 18px;
}

.empty {
  display: grid;
  gap: 4px;
  padding: 40px 0;
  color: var(--muted);
  text-align: center;
}

.day + .day {
  margin-top: 8px;
}

.day-label {
  padding: 12px 0 6px;
  color: var(--faint);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.rows {
  margin: 0;
  padding: 0;
  list-style: none;
}

.row {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 14px;
  padding: 12px 8px;
  margin: 0 -8px;
  border-radius: 14px;
  transition: background var(--duration-ui);
}

.row:hover {
  background: var(--surface);
}

.icon {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 12px;
}

.icon.in {
  background: rgba(52, 211, 153, 0.12);
  color: var(--in);
}

.icon.out {
  background: rgba(255, 255, 255, 0.06);
  color: var(--muted);
}

.what {
  min-width: 0;
}

.type {
  font-weight: 600;
}

.detail {
  overflow: hidden;
  color: var(--muted);
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.money {
  text-align: right;
}

.value {
  font-weight: 600;
}

.after {
  color: var(--faint);
  font-size: 12px;
}

.more {
  width: 100%;
  margin-top: 12px;
}

.row-enter-active {
  transition:
    opacity var(--duration-enter) var(--ease-out),
    transform var(--duration-enter) var(--ease-out),
    background 1.6s;
}

.row-enter-from {
  opacity: 0;
  transform: translateY(-8px);
  background: rgba(139, 92, 246, 0.18);
}
</style>
