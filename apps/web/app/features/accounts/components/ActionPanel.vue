<script setup lang="ts">
import type { MessageKey } from '~/locales/types'
import { newIdempotencyKey } from '~/shared/api/client'
import { API_LIMITS } from '~/types/api-contract'
import { parseAmountToCents } from '~/utils/money'
import type { ActionKind, CompletedAction } from '../types'
import { useMyAccounts } from '../useMyAccounts'

const props = defineProps<{ accountId: string; balanceCents: number }>()
const emit = defineEmits<{ completed: [action: CompletedAction] }>()

const api = useLedgerlyApi()
const { accounts: myAccounts } = useMyAccounts()
const { show } = useToasts()
const { t, money, describeError, decimalSeparator } = useI18n()

const TABS = [
  { kind: 'deposit', label: 'actions.deposit' },
  { kind: 'withdrawal', label: 'actions.withdraw' },
  { kind: 'transfer', label: 'actions.transfer' },
] as const satisfies readonly { kind: ActionKind; label: MessageKey }[]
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
const amountCents = computed(() => parseAmountToCents(amountText.value, decimalSeparator.value))
/** A quick amount, typed the way the current language writes it ("10.00" or "10,00"). */
function typed(cents: number): string {
  return (cents / 100).toFixed(2).replace('.', decimalSeparator.value)
}
const toAccountId = computed(() =>
  destination.value === 'other' ? otherDestination.value.trim() : destination.value,
)

const amountError = computed(() => {
  if (!amountText.value.trim()) return t('actions.enterAmount')
  if (amountCents.value === null) return t('actions.invalidAmount')
  if (amountCents.value > API_LIMITS.amountMaxCents) {
    return t('actions.overLimit', { limit: money(API_LIMITS.amountMaxCents) })
  }
  if (kind.value !== 'deposit' && amountCents.value > props.balanceCents) {
    return t('actions.overBalance', { balance: money(props.balanceCents) })
  }
  return null
})

const destinationError = computed(() => {
  if (kind.value !== 'transfer') return null
  if (!toAccountId.value) return t('actions.chooseRecipient')
  if (!UUID.test(toAccountId.value)) return t('actions.invalidId')
  if (toAccountId.value === props.accountId) return t('actions.sameAccount')
  return null
})

const canSubmit = computed(() => !amountError.value && !destinationError.value)
const submitLabel = computed(() => {
  const amount = amountCents.value ? ` ${money(amountCents.value)}` : ''
  const verb = { deposit: 'actions.deposit', withdrawal: 'actions.withdraw', transfer: 'actions.send' } as const
  return t(verb[kind.value]) + amount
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
      show({ kind: 'success', title: t('actions.deposited', { amount: money(body.amount_cents) }) })
    } else if (kind.value === 'withdrawal') {
      await api.withdraw(props.accountId, body, key)
      show({ kind: 'success', title: t('actions.withdrew', { amount: money(body.amount_cents) }) })
    } else {
      const { data } = await api.transfer(
        { ...body, from_account_id: props.accountId, to_account_id: toAccountId.value },
        key,
      )
      show({
        kind: 'success',
        title: t('actions.sent', {
          amount: money(body.amount_cents),
          name: data.to_account.owner_name,
        }),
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
    serverError.value = describeError(error)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <section class="card panel rise" style="--i: 1" :aria-label="t('actions.region')">
    <div class="tabs" role="tablist" :aria-label="t('actions.operation')">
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
        {{ t(tab.label) }}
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
        <label class="label" for="amount">{{ t('actions.amount') }}</label>
        <div class="amount-input">
          <span class="currency" aria-hidden="true">$</span>
          <input
            id="amount"
            v-model="amountText"
            class="input num"
            inputmode="decimal"
            autocomplete="off"
            :placeholder="typed(0)"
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
            @click="amountText = typed(cents)"
          >
            {{ money(cents) }}
          </button>
        </div>
        <p v-if="touched && amountError" id="amount-error" class="error-text">{{ amountError }}</p>
      </div>

      <div v-if="kind === 'transfer'" class="field">
        <label class="label" for="destination">{{ t('actions.to') }}</label>
        <select id="destination" v-model="destination" class="input">
          <option v-for="item in recipients" :key="item.id" :value="item.id">
            {{ item.owner_name }} · {{ item.id.slice(0, 8) }}
          </option>
          <option value="other">{{ t('actions.otherAccount') }}</option>
        </select>
        <input
          v-if="destination === 'other'"
          v-model="otherDestination"
          class="input mono"
          :placeholder="t('actions.destinationPlaceholder')"
          :aria-label="t('actions.destinationLabel')"
          :aria-invalid="touched && !!destinationError"
        >
        <p v-if="touched && destinationError" class="error-text">{{ destinationError }}</p>
      </div>

      <div class="field">
        <label class="label" for="description">
          {{ t('actions.description') }} <span class="hint">{{ t('actions.optional') }}</span>
        </label>
        <input
          id="description"
          v-model="description"
          class="input"
          :maxlength="API_LIMITS.descriptionMaxLength"
          :placeholder="t(kind === 'deposit' ? 'actions.depositPlaceholder' : 'actions.spendPlaceholder')"
        >
      </div>

      <p v-if="serverError" class="server-error" role="alert">{{ serverError }}</p>

      <button class="btn btn-primary submit" type="submit" :disabled="submitting">
        <span v-if="submitting" class="spinner" aria-hidden="true" />
        {{ submitting ? t('actions.processing') : submitLabel }}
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
  transition: color var(--duration-ui);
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
  transition: transform var(--duration-ui) var(--ease-in-out);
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
