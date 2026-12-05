import { describe, expect, it, vi } from 'vitest'
import { createLedgerlyClient, type RequestRecord } from '../app/shared/api/client'
import { ApiError } from '../app/shared/api/errors'

function respond(status: number, body: unknown, headers: Record<string, string> = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', ...headers },
  })
}

function client(fetch: typeof globalThis.fetch) {
  const records: RequestRecord[] = []
  let clock = 0
  const api = createLedgerlyClient({
    baseUrl: '/ledgerly/api',
    fetch,
    onRequest: (record) => records.push(record),
    now: () => (clock += 5),
  })
  return { api, records }
}

describe('createLedgerlyClient', () => {
  it('sends the idempotency key and reports a replayed answer', async () => {
    const fetch = vi.fn(async () => respond(201, { id: 1 }, { 'Idempotent-Replayed': 'true' }))
    const { api, records } = client(fetch)

    const result = await api.deposit('acc', { amount_cents: 100, description: null }, 'key-1')

    expect(result).toEqual({ data: { id: 1 }, replayed: true })
    const [url, init] = fetch.mock.calls[0] as unknown as [string, RequestInit]
    expect(url).toBe('/ledgerly/api/accounts/acc/deposits')
    expect(init.method).toBe('POST')
    expect((init.headers as Record<string, string>)['Idempotency-Key']).toBe('key-1')
    expect(JSON.parse(init.body as string)).toEqual({ amount_cents: 100, description: null })
    expect(records).toEqual([
      {
        method: 'POST',
        path: '/accounts/acc/deposits',
        idempotencyKey: 'key-1',
        status: 201,
        durationMs: 5,
        replayed: true,
      },
    ])
  })

  it('asks for many accounts in one request', async () => {
    const fetch = vi.fn(async () => respond(200, []))
    const { api } = client(fetch)

    await api.getAccounts(['a', 'b'])

    expect(fetch).toHaveBeenCalledTimes(1)
    expect(fetch.mock.calls[0]![0]).toBe('/ledgerly/api/accounts?ids=a&ids=b')
  })

  it('leaves out empty query values', async () => {
    const fetch = vi.fn(async () => respond(200, { items: [], next_cursor: null }))
    const { api } = client(fetch)

    await api.listTransactions('acc')

    expect(fetch.mock.calls[0]![0]).toBe('/ledgerly/api/accounts/acc/transactions?limit=20')
  })

  it('turns the API error shape into an ApiError with its code', async () => {
    const body = { error: { code: 'insufficient_funds', message: 'Insufficient funds.' } }
    const { api, records } = client(vi.fn(async () => respond(409, body)))

    const failure = await api.withdraw('acc', { amount_cents: 1 }, 'k').catch((error) => error)

    expect(failure).toBeInstanceOf(ApiError)
    expect(failure).toMatchObject({ status: 409, code: 'insufficient_funds' })
    expect(records[0]!.status).toBe(409)
  })

  it('maps an unknown body to unexpected_error and a dropped connection to network_error', async () => {
    const broken = client(vi.fn(async () => new Response('<html>', { status: 502 })))
    await expect(broken.api.health()).rejects.toMatchObject({ code: 'unexpected_error' })

    const offline = client(vi.fn(async () => Promise.reject(new TypeError('Failed to fetch'))))
    await expect(offline.api.health()).rejects.toMatchObject({ status: 0, code: 'network_error' })
    expect(offline.records[0]!.status).toBeNull()
  })
})
