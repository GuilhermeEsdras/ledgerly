/**
 * Format an amount stored as integer cents (the API never uses floats for money).
 */
export function formatCents(cents: number, currency = 'USD', locale = 'en-US'): string {
  if (!Number.isInteger(cents)) {
    throw new TypeError(`Amount must be an integer number of cents, got ${cents}`)
  }
  return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(cents / 100)
}
