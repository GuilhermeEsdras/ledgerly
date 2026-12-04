import type { MessageKey } from '~/locales/types'
import type { components } from '~/types/api'

type Schemas = components['schemas']
export type Account = Schemas['AccountOut']
export type TransactionPage = Schemas['TransactionPage']
export type TransferResult = Schemas['TransferOut']
export type MovementBody = Schemas['MovementCreate']
export type TransferBody = Schemas['TransferCreate']

/** Error with the API's stable `code` (see app/core/errors.py in the API). */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message)
  }

  /** The message in the visitor's language when the code is known; the API's text otherwise. */
  localizedMessage(t: (key: MessageKey) => string): string {
    const key = `errors.${this.code}` as MessageKey
    const translated = t(key)
    return translated === key ? this.message : translated
  }
}

export interface ApiResult<T> {
  data: T
  /** true when the API answered from its idempotency store instead of running again. */
  replayed: boolean
}

export interface RequestLogEntry {
  id: number
  method: string
  path: string
  idempotencyKey: string | null
  status: number | null
  durationMs: number
  replayed: boolean
  at: number
}

/** A fresh key per logical operation. Retrying the same operation reuses its key. */
export function newIdempotencyKey(): string {
  return crypto.randomUUID()
}

/** The last requests this tab sent, newest first: shown in the "Under the hood" panel. */
export function useRequestLog() {
  return useState<RequestLogEntry[]>('request-log', () => [])
}

interface RequestOptions {
  body?: Record<string, unknown>
  query?: Record<string, string | number | undefined>
  idempotencyKey?: string
}

let nextLogId = 1

export function useLedgerlyApi() {
  const base = useRuntimeConfig().public.apiBase
  const log = useRequestLog()

  async function request<T>(
    method: 'GET' | 'POST',
    path: string,
    options: RequestOptions = {},
  ): Promise<ApiResult<T>> {
    const started = performance.now()
    const entry: RequestLogEntry = {
      id: nextLogId++,
      method,
      path,
      idempotencyKey: options.idempotencyKey ?? null,
      status: null,
      durationMs: 0,
      replayed: false,
      at: Date.now(),
    }
    try {
      const response = await $fetch.raw<T>(`${base}${path}`, {
        method,
        body: options.body,
        query: options.query,
        headers: options.idempotencyKey ? { 'Idempotency-Key': options.idempotencyKey } : {},
      })
      entry.status = response.status
      entry.replayed = response.headers.get('idempotent-replayed') === 'true'
      return { data: response._data as T, replayed: entry.replayed }
    } catch (error) {
      const failure = toApiError(error)
      entry.status = failure.status || null
      throw failure
    } finally {
      entry.durationMs = Math.round(performance.now() - started)
      log.value = [entry, ...log.value].slice(0, 12)
    }
  }

  return {
    health: () => request<{ status: string }>('GET', '/health'),
    createAccount: (ownerName: string, idempotencyKey = newIdempotencyKey()) =>
      request<Account>('POST', '/accounts', { body: { owner_name: ownerName }, idempotencyKey }),
    getAccount: (id: string) => request<Account>('GET', `/accounts/${id}`),
    listTransactions: (id: string, page: { limit?: number; before?: number | null } = {}) =>
      request<TransactionPage>('GET', `/accounts/${id}/transactions`, {
        query: { limit: page.limit ?? 20, before: page.before ?? undefined },
      }),
    deposit: (id: string, body: MovementBody, idempotencyKey: string) =>
      request<Schemas['TransactionOut']>('POST', `/accounts/${id}/deposits`, {
        body: { ...body },
        idempotencyKey,
      }),
    withdraw: (id: string, body: MovementBody, idempotencyKey: string) =>
      request<Schemas['TransactionOut']>('POST', `/accounts/${id}/withdrawals`, {
        body: { ...body },
        idempotencyKey,
      }),
    transfer: (body: TransferBody, idempotencyKey: string) =>
      request<TransferResult>('POST', '/transfers', { body: { ...body }, idempotencyKey }),
  }
}

function toApiError(error: unknown): ApiError {
  const response = (error as { response?: { status?: number } } | null)?.response
  if (!response?.status) {
    return new ApiError(0, 'network_error', 'Could not reach the API. Check your connection.')
  }
  const data = (error as { data?: unknown }).data as
    | { error?: { code?: string; message?: string }; detail?: unknown }
    | undefined
  if (data?.error?.code) {
    return new ApiError(response.status, data.error.code, data.error.message ?? 'Request failed.')
  }
  if (response.status === 422) {
    return new ApiError(422, 'validation_error', 'Some fields are not valid. Check the values.')
  }
  return new ApiError(response.status, 'unexpected_error', 'Something went wrong. Try again.')
}
