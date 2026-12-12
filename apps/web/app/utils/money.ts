/**
 * Money helpers. Amounts are always integer cents (see docs/en/DECISIONS.md #1): the API never
 * sends floats, and user input is converted with string math, never `parseFloat(x) * 100`.
 */

/** Format an amount stored as integer cents. */
export function formatCents(cents: number, currency = 'USD', locale = 'en-US'): string {
  if (!Number.isInteger(cents)) {
    throw new TypeError(`Amount must be an integer number of cents, got ${cents}`)
  }
  return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(cents / 100)
}

export type DecimalSeparator = '.' | ','

/**
 * Parse what a person typed into cents, the way their language writes numbers.
 *
 * `decimalSeparator` is the language's decimal point ("." in English, "," in Portuguese and
 * Spanish). The other character groups thousands. When both appear ("1,234.56", "1.234,56")
 * the last one is the decimal point, so a pasted amount in either style still works. A lone
 * separator that isn't the language's decimal point counts as thousands only in groups of
 * three ("1.000" in Portuguese is one thousand); otherwise it is read as a decimal point
 * ("12,50" in English is still 12.50).
 *
 * Returns null for anything that isn't a positive amount with at most two decimals.
 */
export function parseAmountToCents(
  input: string,
  decimalSeparator: DecimalSeparator = '.',
): number | null {
  const text = input
    .trim()
    .replace(/\s/g, '')
    .replace(/^(?:US\$|R\$|\$)/i, '')
  const decimal = findDecimalPoint(text, decimalSeparator)
  const group = decimal === '.' ? ',' : decimal === ',' ? '.' : otherSeparator(decimalSeparator)

  let whole = text
  let fraction = ''
  if (decimal !== null) {
    const at = text.lastIndexOf(decimal)
    whole = text.slice(0, at)
    fraction = text.slice(at + 1)
    if (!/^\d{1,2}$/.test(fraction)) return null
  }
  if (whole.includes(group)) {
    if (!isGrouped(whole, group)) return null
    whole = whole.split(group).join('')
  }
  if (!/^\d+$/.test(whole) || whole.length > 9) return null

  const cents = Number(whole) * 100 + Number(fraction.padEnd(2, '0'))
  return cents > 0 ? cents : null
}

function otherSeparator(separator: DecimalSeparator): DecimalSeparator {
  return separator === '.' ? ',' : '.'
}

/** "1.234.567" with "." : digits in groups of three after the first one to three. */
function isGrouped(text: string, group: DecimalSeparator): boolean {
  const escaped = group === '.' ? '\\.' : ','
  return new RegExp(`^\\d{1,3}(?:${escaped}\\d{3})+$`).test(text)
}

function findDecimalPoint(text: string, preferred: DecimalSeparator): DecimalSeparator | null {
  const lastDot = text.lastIndexOf('.')
  const lastComma = text.lastIndexOf(',')
  if (lastDot !== -1 && lastComma !== -1) return lastDot > lastComma ? '.' : ','
  const only: DecimalSeparator | null = lastDot !== -1 ? '.' : lastComma !== -1 ? ',' : null
  if (only === null || only === preferred) return only
  return isGrouped(text, only) ? null : only
}

/** The decimal point of a language, e.g. "," for "pt-BR". */
export function decimalSeparatorOf(locale: string): DecimalSeparator {
  const part = new Intl.NumberFormat(locale).formatToParts(1.5).find((p) => p.type === 'decimal')
  return part?.value === ',' ? ',' : '.'
}
