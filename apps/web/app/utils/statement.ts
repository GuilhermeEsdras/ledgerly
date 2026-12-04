import type { components } from '~/types/api'

export type Transaction = components['schemas']['TransactionOut']
export type TransactionType = Transaction['type']

const INCOMING: ReadonlySet<TransactionType> = new Set(['deposit', 'transfer_in'])

export function isIncoming(type: TransactionType): boolean {
  return INCOMING.has(type)
}

/** Amount with its direction: positive when money came in, negative when it left. */
export function signedAmount(transaction: Pick<Transaction, 'type' | 'amount_cents'>): number {
  return isIncoming(transaction.type) ? transaction.amount_cents : -transaction.amount_cents
}

export interface StatementDay {
  key: string
  label: string
  items: Transaction[]
}

/** Group a newest-first list by calendar day (in the viewer's time zone). */
export function groupByDay(
  transactions: readonly Transaction[],
  now = new Date(),
  locale = 'en-US',
): StatementDay[] {
  const days: StatementDay[] = []
  for (const transaction of transactions) {
    const date = new Date(transaction.created_at)
    const key = date.toLocaleDateString('en-CA')
    let day = days.at(-1)
    if (day?.key !== key) {
      day = { key, label: dayLabel(date, now, locale), items: [] }
      days.push(day)
    }
    day.items.push(transaction)
  }
  return days
}

function dayLabel(date: Date, now: Date, locale: string): string {
  const startOf = (value: Date) =>
    new Date(value.getFullYear(), value.getMonth(), value.getDate()).getTime()
  const daysAgo = Math.round((startOf(now) - startOf(date)) / 86_400_000)
  if (daysAgo === 0 || daysAgo === 1) {
    // "Today" / "Yesterday" in the viewer's language ("Hoje" / "Ontem" in Portuguese).
    const relative = new Intl.RelativeTimeFormat(locale, { numeric: 'auto' }).format(-daysAgo, 'day')
    return relative.charAt(0).toLocaleUpperCase(locale) + relative.slice(1)
  }
  return date.toLocaleDateString(locale, {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: date.getFullYear() === now.getFullYear() ? undefined : 'numeric',
  })
}
