import type { Account, SavedAccount } from '~/shared/api/types'

export type BalanceState =
  | { kind: 'loading' }
  | { kind: 'ready'; account: Account }
  | { kind: 'missing' }
  | { kind: 'error' }

/**
 * Balances for every saved account with ONE request (GET /accounts?ids=...), instead of one
 * request per card. Re-fetches when the list of ids changes.
 */
export function useAccountBalances(saved: Ref<SavedAccount[]>) {
  const api = useLedgerlyApi()
  const byId = ref<Record<string, BalanceState>>({})
  const ids = computed(() => saved.value.map((account) => account.id))
  let generation = 0

  async function refresh(): Promise<void> {
    const wanted = ids.value
    const current = ++generation
    if (wanted.length === 0) {
      byId.value = {}
      return
    }
    byId.value = Object.fromEntries(wanted.map((id) => [id, byId.value[id] ?? { kind: 'loading' }]))
    try {
      const { data } = await api.getAccounts(wanted)
      if (current !== generation) return
      const found = new Map(data.map((account) => [account.id, account]))
      byId.value = Object.fromEntries(
        wanted.map((id) => {
          const account = found.get(id)
          return [id, account ? { kind: 'ready', account } : { kind: 'missing' }]
        }),
      )
    } catch {
      if (current !== generation) return
      byId.value = Object.fromEntries(wanted.map((id) => [id, { kind: 'error' }]))
    }
  }

  watch(ids, refresh, { immediate: import.meta.client })

  return {
    refresh,
    stateOf: (id: string): BalanceState => byId.value[id] ?? { kind: 'loading' },
  }
}
