/**
 * Money helpers. Amounts are always integer cents (see docs/DECISIONS.md #1): the API never
 * sends floats, and user input is converted with string math, never `parseFloat(x) * 100`.
 */

/** Largest single operation the API accepts (mirrors MAX_AMOUNT_CENTS in the API). */
export const MAX_AMOUNT_CENTS = 100_000_000

/** Format an amount stored as integer cents. */
export function formatCents(cents: number, currency = 'USD', locale = 'en-US'): string {
  if (!Number.isInteger(cents)) {
    throw new TypeError(`Amount must be an integer number of cents, got ${cents}`)
  }
  return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(cents / 100)
}

/**
 * Parse what a person typed ("12", "12.5", "12,50", "1,234.56") into cents.
 * Returns null for anything that isn't a positive amount with at most two decimals.
 */
export function parseAmountToCents(input: string): number | null {
  const text = input.trim().replace(/\s/g, '').replace(/^\$/, '')
  // "1,234.56": comma as thousands separator, dot as decimal point.
  const normalized = /^\d{1,3}(,\d{3})+(\.\d{1,2})?$/.test(text)
    ? text.replace(/,/g, '')
    : text.replace(',', '.')
  const match = /^(\d+)(?:\.(\d{1,2}))?$/.exec(normalized)
  if (!match) return null

  const whole = match[1] ?? '0'
  const fraction = (match[2] ?? '').padEnd(2, '0')
  if (whole.length > 9) return null
  const cents = Number(whole) * 100 + Number(fraction)
  return cents > 0 ? cents : null
}
