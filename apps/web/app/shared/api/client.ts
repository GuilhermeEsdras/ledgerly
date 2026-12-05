/**
 * The Ledgerly HTTP client. Plain TypeScript over `fetch`: no Nuxt, no Vue, no global state, so it
 * runs in a unit test with a fake fetch. Observers (the request log) subscribe through `onRequest`
 * instead of being imported here, which keeps "talk to the API" apart from "show what happened".
 */
import { ApiError } from './errors'
import type {
  Account,
  MovementBody,
  Transaction,
  TransactionPage,
  TransferBody,
  TransferResult,
} from './types'

export interface ApiResult<T> {
  data: T
  /** true when the API answered from its idempotency store instead of running again. */
  replayed: boolean
}

/** One finished request, as an observer sees it. */
export interface RequestRecord {
  method: 'GET' | 'POST'
  path: string
  idempotencyKey: string | null
  /** null when the request never got an answer (network failure). */
  status: number | null
  durationMs: number
  replayed: boolean
}

export interface ClientOptions {
  /** Where the API lives, e.g. "/ledgerly/api". */
  baseUrl: string
  fetch?: typeof fetch
  onRequest?: (record: RequestRecord) => void
  now?: () => number
}

type Query = Record<string, string | number | readonly string[] | null | undefined>

interface RequestOptions {
  body?: object
  query?: Query
  idempotencyKey?: string
}

/** A fresh key per logical operation. Retrying the same operation reuses its key. */
export function newIdempotencyKey(): string {
  return crypto.randomUUID()
}

function toSearch(query: Query = {}): string {
  const params = new URLSearchParams()
  for (const [name, value] of Object.entries(query)) {
    if (value === null || value === undefined) continue
    for (const item of Array.isArray(value) ? value : [value]) params.append(name, String(item))
  }
  const text = params.toString()
  return text ? `?${text}` : ''
}

export function createLedgerlyClient(options: ClientOptions) {
  const doFetch = options.fetch ?? globalThis.fetch.bind(globalThis)
  const now = options.now ?? (() => performance.now())

  async function request<T>(
    method: 'GET' | 'POST',
    path: string,
    { body, query, idempotencyKey }: RequestOptions = {},
  ): Promise<ApiResult<T>> {
    const started = now()
    const record: RequestRecord = {
      method,
      path,
      idempotencyKey: idempotencyKey ?? null,
      status: null,
      durationMs: 0,
      replayed: false,
    }
    const headers: Record<string, string> = { Accept: 'application/json' }
    if (body) headers['Content-Type'] = 'application/json'
    if (idempotencyKey) headers['Idempotency-Key'] = idempotencyKey

    try {
      let response: Response
      try {
        response = await doFetch(`${options.baseUrl}${path}${toSearch(query)}`, {
          method,
          headers,
          body: body ? JSON.stringify(body) : undefined,
        })
      } catch {
        throw ApiError.network()
      }
      record.status = response.status
      const data: unknown = await response.json().catch(() => null)
      if (!response.ok) throw ApiError.fromResponse(response.status, data)
      record.replayed = response.headers.get('idempotent-replayed') === 'true'
      return { data: data as T, replayed: record.replayed }
    } finally {
      record.durationMs = Math.round(now() - started)
      options.onRequest?.(record)
    }
  }

  return {
    health: () => request<{ status: string }>('GET', '/health'),
    createAccount: (ownerName: string, idempotencyKey = newIdempotencyKey()) =>
      request<Account>('POST', '/accounts', { body: { owner_name: ownerName }, idempotencyKey }),
    getAccount: (id: string) => request<Account>('GET', `/accounts/${id}`),
    /** Many accounts in one request (no N+1). Unknown ids are left out of the answer. */
    getAccounts: (ids: readonly string[]) =>
      request<Account[]>('GET', '/accounts', { query: { ids } }),
    listTransactions: (id: string, page: { limit?: number; before?: number | null } = {}) =>
      request<TransactionPage>('GET', `/accounts/${id}/transactions`, {
        query: { limit: page.limit ?? 20, before: page.before },
      }),
    deposit: (id: string, body: MovementBody, idempotencyKey: string) =>
      request<Transaction>('POST', `/accounts/${id}/deposits`, { body, idempotencyKey }),
    withdraw: (id: string, body: MovementBody, idempotencyKey: string) =>
      request<Transaction>('POST', `/accounts/${id}/withdrawals`, { body, idempotencyKey }),
    transfer: (body: TransferBody, idempotencyKey: string) =>
      request<TransferResult>('POST', '/transfers', { body, idempotencyKey }),
  }
}

export type LedgerlyClient = ReturnType<typeof createLedgerlyClient>
