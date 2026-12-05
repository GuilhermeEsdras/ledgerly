export type ApiStatus = 'checking' | 'waking' | 'online' | 'offline'

// A serverless function and a database that scales to zero can take a few seconds to answer the
// first request after a quiet period, so one failed check isn't enough to call the API down.
export const HEALTH_RETRY_DELAYS_MS = [1500, 4000] as const

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

/**
 * Check the API, retrying while it wakes up. `check` and `wait` are injectable for tests.
 * Reports every state change through `onStatus` and resolves with the final one.
 */
export async function checkWithRetries(
  check: () => Promise<unknown>,
  onStatus: (status: ApiStatus) => void,
  delays: readonly number[] = HEALTH_RETRY_DELAYS_MS,
  wait: (ms: number) => Promise<unknown> = sleep,
): Promise<ApiStatus> {
  onStatus('checking')
  for (let attempt = 0; ; attempt++) {
    try {
      await check()
      onStatus('online')
      return 'online'
    } catch {
      const delay = delays[attempt]
      if (delay === undefined) break
      onStatus('waking')
      await wait(delay)
    }
  }
  onStatus('offline')
  return 'offline'
}

export function useApiHealth() {
  const api = useLedgerlyApi()
  const status = useState<ApiStatus>('api-status', () => 'checking')

  function check(): Promise<ApiStatus> {
    return checkWithRetries(api.health, (next) => (status.value = next))
  }

  return { status, check }
}
