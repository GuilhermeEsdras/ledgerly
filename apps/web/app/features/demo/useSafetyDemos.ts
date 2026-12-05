import { newIdempotencyKey } from '~/shared/api/client'
import type { Account } from '~/shared/api/types'
import type { CompletedAction } from '../accounts/types'

interface SafetyDemoOptions {
  accountId: Ref<string>
  account: Ref<Account | null>
  refresh: () => Promise<void>
}

/**
 * The two "try to break it" buttons of the account page:
 * - replay: send the last successful write again with the SAME Idempotency-Key;
 * - race: fire two withdrawals of the whole balance at the same moment.
 */
export function useSafetyDemos({ accountId, account, refresh }: SafetyDemoOptions) {
  const api = useLedgerlyApi()
  const { show } = useToasts()
  const { t, money, describeError } = useI18n()
  const lastWrite = ref<CompletedAction | null>(null)
  const busy = ref(false)

  function remember(action: CompletedAction | null): void {
    lastWrite.value = action
  }

  async function replayLastWrite(): Promise<void> {
    const action = lastWrite.value
    if (!action || busy.value) return
    busy.value = true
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
        title: result.replayed ? t('account.replayed') : t('account.ranAgain'),
        message: result.replayed
          ? t('account.replayedText', { key: key.slice(0, 8) })
          : undefined,
      })
    } catch (error) {
      show({ kind: 'error', title: t('account.replayFailed'), message: describeError(error) })
    } finally {
      busy.value = false
    }
  }

  /** Row locking lets only one of the two through; the other sees a zero balance and gets 409. */
  async function raceWithdrawals(): Promise<void> {
    if (!account.value || busy.value) return
    const balance = account.value.balance_cents
    if (balance === 0) {
      show({
        kind: 'info',
        title: t('account.raceNeedsBalance'),
        message: t('account.raceNeedsBalanceText'),
      })
      return
    }
    busy.value = true
    try {
      const body = { amount_cents: balance, description: t('account.raceDescription') }
      const results = await Promise.allSettled([
        api.withdraw(accountId.value, body, newIdempotencyKey()),
        api.withdraw(accountId.value, body, newIdempotencyKey()),
      ])
      const won = results.filter((result) => result.status === 'fulfilled').length
      await refresh()
      show({
        kind: won === 1 ? 'success' : 'error',
        title: won === 1 ? t('account.raceOneWon') : t('account.raceManyWon', { count: won }),
        message: won === 1 ? t('account.raceOneWonText', { zero: money(0) }) : undefined,
      })
    } finally {
      busy.value = false
    }
  }

  return { lastWrite, busy, remember, replayLastWrite, raceWithdrawals }
}
