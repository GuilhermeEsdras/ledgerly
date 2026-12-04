<script setup lang="ts">
import { ApiError, newIdempotencyKey } from '~/composables/useWalletApi'
import { MAX_AMOUNT_CENTS, parseAmountToCents } from '~/utils/money'

export type ActionKind = 'deposit' | 'withdrawal' | 'transfer'

export interface CompletedAction {
  kind: ActionKind
  idempotencyKey: string
  amountCents: number
  description: string | null
  toAccountId: string | null
}

const props = defineProps<{ accountId: string; balanceCents: number }>()
const emit = defineEmits<{ completed: [action: CompletedAction] }>()

const api = useWalletApi()
const { accounts: myAccounts } = useMyAccounts()
const { show } = useToasts()

const TABS: { kind: ActionKind; label: string }[] = [
  { kind: 'deposit', label: 'Deposit' },
  { kind: 'withdrawal', label: 'Withdraw' },
  { kind: 'transfer', label: 'Transfer' },
]
const QUICK_AMOUNTS = [1000, 5000, 10000]
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

const kind = ref<ActionKind>('deposit')
const amountText = ref('')
const description = ref('')
const destination = ref('')
const otherDestination = ref('')
const submitting = ref(false)
const touched = ref(false)
const serverError = ref<string | null>(null)

// One key per logical operation. It survives a failed attempt (so a retry after a timeout
// can't run twice) and is replaced when the request changes or after a success.
const idempotencyKey = ref(newIdempotencyKey())
watch([kind, amountText, description, destination, otherDestination], () => {
  idempotencyKey.value = newIdempotencyKey()
  serverError.value = null
})

const recipients = computed(() => myAccounts.value.filter((item) => item.id !== props.accountId))
const amountCents = computed(() => parseAmountToCents(amountText.value))
const toAccountId = computed(() =>
  destination.value === 'other' ? otherDestination.value.trim() : destination.value,
)

const amountError = computed(() => {
  if (!amountText.value.trim()) return 'Enter an amount.'
  if (amountCents.value === null) return 'Use a positive amount with up to two decimals.'
  if (amountCents.value > MAX_AMOUNT_CENTS) return 'The limit per operation is $1,000,000.00.'
  if (kind.value !== 'deposit' && amountCents.value > props.balanceCents) {
    return `That's more than the available ${formatCents(props.balanceCents)}.`
  }
  return null
})

const destinationError = computed(() => {
  if (kind.value !== 'transfer') return null
  if (!toAccountId.value) return 'Choose who receives the money.'
  if (!UUID.test(toAccountId.value)) return 'Paste a valid account ID.'
  if (toAccountId.value === props.accountId) return 'Pick a different account.'
  return null
})

const canSubmit = computed(() => !amountError.value && !destinationError.value)
const submitLabel = computed(() => {
  const amount = amountCents.value ? ` ${formatCents(amountCents.value)}` : ''
  return { deposit: 'Deposit', withdrawal: 'Withdraw', transfer: 'Send' }[kind.value] + amount
})

watch(
  recipients,
  (list) => {
    if (!destination.value) destination.value = list[0]?.id ?? 'other'
  },
  { immediate: true },
)

async function submit() {
  touched.value = true
  if (!canSubmit.value || amountCents.value === null || submitting.value) return

  submitting.value = true
  serverError.value = null
  const key = idempotencyKey.value
  const body = { amount_cents: amountCents.value, description: description.value.trim() || null }
  try {
    if (kind.value === 'deposit') {
      await api.deposit(props.accountId, body, key)
      show({ kind: 'success', title: `Deposited ${formatCents(body.amount_cents)}` })
    } else if (kind.value === 'withdrawal') {
      await api.withdraw(props.accountId, body, key)
      show({ kind: 'success', title: `Withdrew ${formatCents(body.amount_cents)}` })
    } else {
      const { data } = await api.transfer(
        { ...body, from_account_id: props.accountId, to_account_id: toAccountId.value },
        key,
      )
      show({
        kind: 'success',
        title: `Sent ${formatCents(body.amount_cents)} to ${data.to_account.owner_name}`,
      })
    }
    emit('completed', {
      kind: kind.value,
      idempotencyKey: key,
      amountCents: body.amount_cents,
      description: body.description,
      toAccountId: kind.value === 'transfer' ? toAccountId.value : null,
    })
    amountText.value = ''
    description.value = ''
    touched.value = false
  } catch (error) {
    serverError.value =
      error instanceof ApiError ? error.message : 'Something went wrong. Try again.'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <section class="card panel rise" style="--i: 1" aria-label="Move money">
    <div class="tabs" role="tablist" aria-label="Operation">
      <button
        v-for="tab in TABS"
        :id="`tab-${tab.kind}`"
        :key="tab.kind"
        type="button"
        role="tab"
        class="tab"
        :aria-selected="kind === tab.kind"
        aria-controls="action-form"
        @click="kind = tab.kind"
      >
        {{ tab.label }}
      </button>
      <span class="indicator" :style="{ '--tab': TABS.findIndex((t) => t.kind === kind) }" />
    </div>

    <form
      id="action-form"
      class="form"
      role="tabpanel"
      :aria-labelledby="`tab-${kind}`"
      novalidate
      @submit.prevent="submit"
    >
      <div class="field">
        <label class="label" for="amount">Amount (USD)</label>
        <div class="amount-input">
          <span class="currency" aria-hidden="true">$</span>
          <input
            id="amount"
            v-model="amountText"
            class="input num"
            inputmode="decimal"
            autocomplete="off"
            placeholder="0.00"
            :aria-invalid="touched && !!amountError"
            aria-describedby="amount-error"
          >
        </div>
        <div class="quick">
          <button
            v-for="cents in QUICK_AMOUNTS"
            :key="cents"
            type="button"
            class="btn btn-sm"
            @click="amountText = (cents / 100).toFixed(2)"
          >
            {{ formatCents(cents) }}
          </button>
        </div>
        <p v-if="touched && amountError" id="amount-error" class="error-text">{{ amountError }}</p>
      </div>

      <div v-if="kind === 'transfer'" class="field">
        <label class="label" for="destination">To</label>
        <select id="destination" v-model="destination" class="input">
          <option v-for="item in recipients" :key="item.id" :value="item.id">
            {{ item.owner_name }} · {{ item.id.slice(0, 8) }}
          </option>
          <option value="other">Another account (paste its ID)</option>
        </select>
        <input
          v-if="destination === 'other'"
          v-model="otherDestination"
          class="input mono"
          placeholder="Account ID, e.g. 3f2b…"
          aria-label="Destination account ID"
          :aria-invalid="touched && !!destinationError"
        >
        <p v-if="touched && destinationError" class="error-text">{{ destinationError }}</p>
      </div>

      <div class="field">
        <label class="label" for="description">Description <span class="hint">optional</span></label>
        <input
          id="description"
          v-model="description"
          class="input"
          maxlength="140"
          :placeholder="kind === 'deposit' ? 'Salary, refund…' : 'Rent, dinner…'"
        >
      </div>

      <p v-if="serverError" class="server-error" role="alert">{{ serverError }}</p>

      <button class="btn btn-primary submit" type="submit" :disabled="submitting">
        <span v-if="submitting" class="spinner" aria-hidden="true" />
        {{ submitting ? 'Processing…' : submitLabel }}
      </button>
      <p class="key hint">
        Idempotency-Key <span class="mono">{{ idempotencyKey.slice(0, 13) }}…</span>
      </p>
    </form>
  </section>
</template>

<style scoped>
.panel {
  padding: 8px;
}

.tabs {
  position: relative;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 4px;
  border-radius: 16px;
  background: rgba(0, 0, 0, 0.25);
}

.tab {
  position: relative;
  z-index: 1;
  min-height: 40px;
  border: 0;
  border-radius: 12px;
  background: none;
  color: var(--muted);
  font: inherit;
  font-weight: 600;
  cursor: pointer;
  transition: color 0.2s;
}

.tab[aria-selected='true'] {
  color: var(--text);
}

.indicator {
  position: absolute;
  top: 4px;
  bottom: 4px;
  left: 4px;
  width: calc((100% - 8px) / 3);
  border: 1px solid var(--hairline-strong);
  border-radius: 12px;
  background: var(--surface-strong);
  transform: translateX(calc(var(--tab) * 100%));
  transition: transform 0.35s var(--ease);
}

.form {
  display: grid;
  gap: 18px;
  padding: 20px 16px 16px;
}

.amount-input {
  position: relative;
}

.currency {
  position: absolute;
  top: 50%;
  left: 14px;
  color: var(--muted);
  font-size: 18px;
  transform: translateY(-50%);
}

.amount-input .input {
  min-height: 56px;
  padding-left: 32px;
  font-size: 22px;
  font-weight: 600;
}

.quick {
  display: flex;
  gap: 8px;
}

.server-error {
  padding: 12px 14px;
  border: 1px solid rgba(251, 113, 133, 0.35);
  border-radius: var(--radius-sm);
  background: rgba(251, 113, 133, 0.08);
  color: #fecdd3;
  font-size: 14px;
}

.submit {
  min-height: 50px;
  font-size: 16px;
}

.key {
  margin-top: -8px;
  text-align: center;
}
</style>
