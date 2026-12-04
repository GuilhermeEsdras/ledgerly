export interface SavedAccount {
  id: string
  owner_name: string
}

// Prefixed key: every lab project shares the lab.esdras.tech origin and its localStorage.
const STORAGE_KEY = 'wallet_accounts'

/**
 * Accounts this browser created or opened. There is no sign-in yet (see the roadmap), so the
 * account id works as the access link and is kept only here, on this device.
 */
export function useMyAccounts() {
  const accounts = useState<SavedAccount[]>('my-accounts', () => [])
  const loaded = useState('my-accounts-loaded', () => false)

  function load(): void {
    if (!import.meta.client || loaded.value) return
    try {
      const parsed: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]')
      accounts.value = Array.isArray(parsed) ? parsed.filter(isSavedAccount) : []
    } catch {
      accounts.value = []
    }
    loaded.value = true
  }

  function persist(): void {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(accounts.value))
  }

  function remember(account: SavedAccount): void {
    load()
    const rest = accounts.value.filter((item) => item.id !== account.id)
    accounts.value = [{ id: account.id, owner_name: account.owner_name }, ...rest]
    persist()
  }

  function forget(id: string): void {
    accounts.value = accounts.value.filter((item) => item.id !== id)
    persist()
  }

  function nameOf(id: string | null | undefined): string | null {
    return accounts.value.find((item) => item.id === id)?.owner_name ?? null
  }

  return { accounts, loaded, load, remember, forget, nameOf }
}

function isSavedAccount(value: unknown): value is SavedAccount {
  const item = value as SavedAccount | null
  return typeof item?.id === 'string' && typeof item.owner_name === 'string'
}
