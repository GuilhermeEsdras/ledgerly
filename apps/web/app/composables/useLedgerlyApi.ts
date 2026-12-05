import { createLedgerlyClient } from '~/shared/api/client'

/**
 * The API client for this app: the plain client in shared/api, pointed at the configured base
 * and observed by the request log. Wiring only; no request logic lives here.
 */
export function useLedgerlyApi() {
  const { record } = useRequestLog()
  return createLedgerlyClient({ baseUrl: useRuntimeConfig().public.apiBase, onRequest: record })
}
