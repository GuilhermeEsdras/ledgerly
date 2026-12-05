import { ApiError } from '~/shared/api/errors'
import type { Account, Transaction } from '~/shared/api/types'
import { useMyAccounts } from './useMyAccounts'

export type DetailStatus = 'loading' | 'ready' | 'not-found' | 'error'

/** 404 is an unknown account; a validation error means the id in the link isn't a UUID. */
function isMissingAccount(error: unknown): boolean {
  return (
    error instanceof ApiError &&
    (error.code === 'account_not_found' || error.code === 'validation_error')
  )
}

/** One account's balance and statement: first load, incremental refresh, older pages. */
export function useAccountDetail(accountId: Ref<string>) {
  const api = useLedgerlyApi()
  const { show } = useToasts()
  const { t } = useI18n()
  const { remember } = useMyAccounts()

  const account = ref<Account | null>(null)
  const transactions = ref<Transaction[]>([])
  const nextCursor = ref<number | null>(null)
  const status = ref<DetailStatus>('loading')
  const loadingMore = ref(false)

  async function fetchBoth() {
    const [{ data: found }, { data: page }] = await Promise.all([
      api.getAccount(accountId.value),
      api.listTransactions(accountId.value),
    ])
    return { found, page }
  }

  async function load(): Promise<void> {
    status.value = 'loading'
    try {
      const { found, page } = await fetchBoth()
      account.value = found
      transactions.value = page.items
      nextCursor.value = page.next_cursor ?? null
      remember(found)
      status.value = 'ready'
    } catch (error) {
      status.value = isMissingAccount(error) ? 'not-found' : 'error'
    }
  }

  /** New balance, plus only the transactions that arrived since the last load. */
  async function refresh(): Promise<void> {
    const { found, page } = await fetchBoth()
    account.value = found
    const newestId = transactions.value[0]?.id ?? 0
    transactions.value = [...page.items.filter((item) => item.id > newestId), ...transactions.value]
  }

  async function loadMore(): Promise<void> {
    if (nextCursor.value === null || loadingMore.value) return
    loadingMore.value = true
    try {
      const { data } = await api.listTransactions(accountId.value, { before: nextCursor.value })
      transactions.value = [...transactions.value, ...data.items]
      nextCursor.value = data.next_cursor ?? null
    } catch {
      show({ kind: 'error', title: t('account.olderFailed') })
    } finally {
      loadingMore.value = false
    }
  }

  return { account, transactions, nextCursor, status, loadingMore, load, refresh, loadMore }
}
