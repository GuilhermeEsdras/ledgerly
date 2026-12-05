<script setup lang="ts">
import type { Account, Transaction } from '~/shared/api/types'
import { buildSparkline } from '~/utils/sparkline'
import { signedAmount } from '~/utils/statement'

const props = defineProps<{ account: Account; transactions: Transaction[] }>()
const { t, money } = useI18n()

const WIDTH = 600
const HEIGHT = 120

/** Balance over the loaded statement, oldest first, starting from before the oldest row. */
const series = computed(() => {
  const ordered = [...props.transactions].reverse()
  const first = ordered[0]
  if (!first) return []
  return [
    first.balance_after_cents - signedAmount(first),
    ...ordered.map((transaction) => transaction.balance_after_cents),
  ]
})

const chart = computed(() => buildSparkline(series.value, WIDTH, HEIGHT, 8))

const totals = computed(() => {
  let incoming = 0
  let outgoing = 0
  for (const transaction of props.transactions) {
    const amount = signedAmount(transaction)
    if (amount > 0) incoming += amount
    else outgoing -= amount
  }
  return { incoming, outgoing }
})
</script>

<template>
  <section class="card balance rise" aria-labelledby="balance-label">
    <div class="top">
      <p id="balance-label" class="eyebrow">{{ t('balance.available') }}</p>
      <span class="live"><span class="pulse" aria-hidden="true" />{{ t('balance.live') }}</span>
    </div>

    <p class="amount">
      <AnimatedAmount :cents="account.balance_cents" />
    </p>

    <div class="chart" aria-hidden="true">
      <svg
        v-if="chart"
        :key="chart.line"
        :viewBox="`0 0 ${WIDTH} ${HEIGHT}`"
        preserveAspectRatio="none"
      >
        <defs>
          <linearGradient id="balance-fill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0.35" />
            <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0" />
          </linearGradient>
          <linearGradient id="balance-stroke" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stop-color="#c4b5fd" />
            <stop offset="100%" stop-color="#38bdf8" />
          </linearGradient>
        </defs>
        <path :d="chart.area" fill="url(#balance-fill)" class="area" />
        <path
          :d="chart.line"
          fill="none"
          stroke="url(#balance-stroke)"
          stroke-width="2.5"
          vector-effect="non-scaling-stroke"
          pathLength="1"
          class="line"
        />
      </svg>
      <p v-else class="empty">{{ t('balance.chartEmpty') }}</p>
    </div>

    <dl class="totals">
      <div>
        <dt>{{ t('balance.moneyIn') }}</dt>
        <dd class="num amount-in">+{{ money(totals.incoming) }}</dd>
      </div>
      <div>
        <dt>{{ t('balance.moneyOut') }}</dt>
        <dd class="num">−{{ money(totals.outgoing) }}</dd>
      </div>
      <div>
        <dt>{{ t('balance.transactions') }}</dt>
        <dd class="num">{{ transactions.length }}</dd>
      </div>
    </dl>
  </section>
</template>

<style scoped>
.balance {
  overflow: hidden;
  padding: 24px;
  background:
    radial-gradient(30rem 14rem at 100% 0%, rgba(56, 189, 248, 0.12), transparent 70%),
    radial-gradient(26rem 16rem at 0% 100%, rgba(139, 92, 246, 0.16), transparent 70%),
    var(--surface);
}

.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.live {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--muted);
  font-size: 12px;
}

.pulse {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--in);
  box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.6);
  animation: pulse 2.2s infinite;
}

.amount {
  margin: 10px 0 18px;
  font-size: clamp(38px, 6vw, 54px);
  font-weight: 700;
  letter-spacing: -0.035em;
  line-height: 1;
}

.chart {
  height: 120px;
  margin: 0 -24px;
}

.chart svg {
  display: block;
  width: 100%;
  height: 100%;
}

.line {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: draw var(--duration-reveal) var(--ease-out) forwards;
}

.area {
  animation: fade var(--duration-reveal) var(--ease-out) both;
}

.empty {
  display: grid;
  place-items: center;
  height: 100%;
  margin: 0 24px;
  border: 1px dashed var(--hairline-strong);
  border-radius: var(--radius-sm);
  color: var(--faint);
  font-size: 13px;
  text-align: center;
}

.totals {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 18px 0 0;
  padding-top: 18px;
  border-top: 1px solid var(--hairline);
}

.totals dt {
  color: var(--faint);
  font-size: 12px;
}

.totals dd {
  margin: 2px 0 0;
  font-weight: 600;
  white-space: nowrap;
}

/* Three amounts don't fit side by side on a phone; the count drops to its own row. */
@media (max-width: 420px) {
  .totals {
    grid-template-columns: 1fr 1fr;
  }
}

@keyframes draw {
  to {
    stroke-dashoffset: 0;
  }
}

@keyframes fade {
  from {
    opacity: 0;
  }
}

@keyframes pulse {
  70% {
    box-shadow: 0 0 0 8px rgba(52, 211, 153, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(52, 211, 153, 0);
  }
}
</style>
