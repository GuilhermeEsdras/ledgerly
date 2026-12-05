import { describe, expect, it } from 'vitest'
import type { Transaction } from '../app/shared/api/types'
import { groupByDay, signedAmount } from '../app/utils/statement'

function tx(id: number, createdAt: string, type: Transaction['type'] = 'deposit'): Transaction {
  return {
    id,
    account_id: 'a',
    type,
    amount_cents: 100,
    balance_after_cents: 100,
    transfer_id: null,
    counterparty_account_id: null,
    description: null,
    created_at: createdAt,
  }
}

describe('signedAmount', () => {
  it('is positive for money in and negative for money out', () => {
    expect(signedAmount({ type: 'deposit', amount_cents: 500 })).toBe(500)
    expect(signedAmount({ type: 'transfer_in', amount_cents: 500 })).toBe(500)
    expect(signedAmount({ type: 'withdrawal', amount_cents: 500 })).toBe(-500)
    expect(signedAmount({ type: 'transfer_out', amount_cents: 500 })).toBe(-500)
  })
})

describe('groupByDay', () => {
  const now = new Date(2026, 11, 4, 15, 0)

  it('groups consecutive transactions of the same day, keeping order', () => {
    const days = groupByDay(
      [
        tx(4, new Date(2026, 11, 4, 14).toISOString()),
        tx(3, new Date(2026, 11, 4, 9).toISOString()),
        tx(2, new Date(2026, 11, 3, 20).toISOString()),
        tx(1, new Date(2026, 10, 20, 8).toISOString()),
      ],
      now,
    )

    expect(days.map((day) => day.label)).toEqual(['Today', 'Yesterday', 'Fri, Nov 20'])
    expect(days[0]!.items.map((item) => item.id)).toEqual([4, 3])
  })

  it('labels days in the viewer language', () => {
    const days = groupByDay(
      [
        tx(3, new Date(2026, 11, 4, 9).toISOString()),
        tx(2, new Date(2026, 11, 3, 20).toISOString()),
        tx(1, new Date(2026, 10, 20, 8).toISOString()),
      ],
      now,
      'pt-BR',
    )
    expect(days.map((day) => day.label)).toEqual(['Hoje', 'Ontem', 'sex., 20 de nov.'])
  })

  it('shows the year for older years', () => {
    const [day] = groupByDay([tx(1, new Date(2025, 0, 2).toISOString())], now)
    expect(day!.label).toBe('Thu, Jan 2, 2025')
  })
})
