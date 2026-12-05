import type { SavedAccount } from '~/shared/api/types'

// Prefixed key: every lab project shares the lab.esdras.tech origin and its localStorage.
export const STORAGE_KEY = 'ledgerly_accounts'
// The key used before the rename to Ledgerly. Read once, copied to STORAGE_KEY, then removed.
export const LEGACY_STORAGE_KEY = 'wallet_accounts'

function isSavedAccount(value: unknown): value is SavedAccount {
  const item = value as SavedAccount | null
  return typeof item?.id === 'string' && typeof item.owner_name === 'string'
}

/** Parse what is stored, keeping only well-formed entries. Never throws. */
export function parseSavedAccounts(raw: string | null): SavedAccount[] {
  try {
    const parsed: unknown = JSON.parse(raw ?? '[]')
    return Array.isArray(parsed)
      ? parsed.filter(isSavedAccount).map(({ id, owner_name }) => ({ id, owner_name }))
      : []
  } catch {
    return []
  }
}

/** Move accounts saved under the old key to the new one (one time, per browser). */
export function migrateLegacyKey(storage: Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>) {
  const legacy = storage.getItem(LEGACY_STORAGE_KEY)
  if (legacy === null) return
  if (storage.getItem(STORAGE_KEY) === null) {
    storage.setItem(STORAGE_KEY, JSON.stringify(parseSavedAccounts(legacy)))
  }
  storage.removeItem(LEGACY_STORAGE_KEY)
}

/**
 * Accounts this browser created or opened. There is no sign-in yet (see the roadmap), so the
 * account id works as the access link and is kept only here, on this device.
 */
export function useMyAccounts() {
  const accounts = useState<SavedAccount[]>('my-accounts', () => [])
  const loaded = useState('my-accounts-loaded', () => false)

  function load(): void {
    if (!import.meta.client || loaded.value) return
    migrateLegacyKey(localStorage)
    accounts.value = parseSavedAccounts(localStorage.getItem(STORAGE_KEY))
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
