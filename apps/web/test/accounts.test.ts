import { describe, expect, it, vi } from 'vitest'
import { checkWithRetries } from '../app/features/accounts/useApiHealth'
import {
  LEGACY_STORAGE_KEY,
  STORAGE_KEY,
  migrateLegacyKey,
  parseSavedAccounts,
} from '../app/features/accounts/useMyAccounts'

function memoryStorage(initial: Record<string, string>) {
  const data = new Map(Object.entries(initial))
  return {
    data,
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => void data.set(key, value),
    removeItem: (key: string) => void data.delete(key),
  }
}

describe('saved accounts', () => {
  it('keep only well-formed entries and never throw', () => {
    const raw = JSON.stringify([{ id: 'a', owner_name: 'Ada', extra: 1 }, { id: 2 }, null])

    expect(parseSavedAccounts(raw)).toEqual([{ id: 'a', owner_name: 'Ada' }])
    expect(parseSavedAccounts('not json')).toEqual([])
    expect(parseSavedAccounts(null)).toEqual([])
  })

  it('move from the old wallet_accounts key to ledgerly_accounts once', () => {
    const saved = JSON.stringify([{ id: 'a', owner_name: 'Ada' }])
    const storage = memoryStorage({ [LEGACY_STORAGE_KEY]: saved })

    migrateLegacyKey(storage)

    expect(storage.data.get(STORAGE_KEY)).toBe(saved)
    expect(storage.data.has(LEGACY_STORAGE_KEY)).toBe(false)
  })

  it('never overwrite accounts already saved under the new key', () => {
    const current = JSON.stringify([{ id: 'b', owner_name: 'Grace' }])
    const storage = memoryStorage({
      [STORAGE_KEY]: current,
      [LEGACY_STORAGE_KEY]: JSON.stringify([{ id: 'a', owner_name: 'Ada' }]),
    })

    migrateLegacyKey(storage)

    expect(storage.data.get(STORAGE_KEY)).toBe(current)
    expect(storage.data.has(LEGACY_STORAGE_KEY)).toBe(false)
  })
})

describe('checkWithRetries', () => {
  it('waits for a waking API before calling it offline', async () => {
    const check = vi.fn().mockRejectedValueOnce(new Error('cold')).mockResolvedValueOnce('ok')
    const statuses: string[] = []

    const result = await checkWithRetries(check, (s) => statuses.push(s), [10], async () => {})

    expect(result).toBe('online')
    expect(statuses).toEqual(['checking', 'waking', 'online'])
  })

  it('gives up after the last delay', async () => {
    const check = vi.fn().mockRejectedValue(new Error('down'))
    const waits: number[] = []

    const result = await checkWithRetries(check, () => {}, [10, 20], async (ms) => waits.push(ms))

    expect(result).toBe('offline')
    expect(check).toHaveBeenCalledTimes(3)
    expect(waits).toEqual([10, 20])
  })
})
