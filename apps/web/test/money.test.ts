import { describe, expect, it } from 'vitest'
import { decimalSeparatorOf, formatCents, parseAmountToCents } from '../app/utils/money'

describe('formatCents', () => {
  it('formats cents as currency', () => {
    expect(formatCents(12345)).toBe('$123.45')
    expect(formatCents(0)).toBe('$0.00')
    expect(formatCents(-500)).toBe('-$5.00')
  })

  it('supports other currencies and locales', () => {
    expect(formatCents(12345, 'BRL', 'pt-BR')).toBe('R$\u00A0123,45')
  })

  it('rejects non-integer amounts', () => {
    expect(() => formatCents(10.5)).toThrow(TypeError)
  })
})

describe('parseAmountToCents', () => {
  it.each([
    ['12', 1200],
    ['12.5', 1250],
    ['12.05', 1205],
    ['12,50', 1250],
    [' $1,234.56 ', 123456],
    ['0.01', 1],
    ['0.1', 10],
  ])('parses %s as %i cents', (input, cents) => {
    expect(parseAmountToCents(input)).toBe(cents)
  })

  it('avoids floating-point rounding (0.29 * 100 = 28.999…)', () => {
    expect(parseAmountToCents('0.29')).toBe(29)
    expect(parseAmountToCents('1.15')).toBe(115)
  })

  it.each(['', 'abc', '0', '0.00', '-5', '1.234', '1e3', '12.', '1234567890'])(
    'rejects %j',
    (input) => {
      expect(parseAmountToCents(input)).toBeNull()
    },
  )

  describe('with a comma as the decimal point (pt-BR, es)', () => {
    it.each([
      ['12,50', 1250],
      ['1.000', 100000],
      ['1.234,56', 123456],
      ['R$ 1.500,00', 150000],
      ['12.5', 1250],
      ['1,234.56', 123456],
      ['1.234.567', 123456700],
    ])('parses %s as %i cents', (input, cents) => {
      expect(parseAmountToCents(input, ',')).toBe(cents)
    })

    it.each(['1,234', '1.234.56', '1.23.456', '12,'])('rejects %j', (input) => {
      expect(parseAmountToCents(input, ',')).toBeNull()
    })
  })
})

describe('decimalSeparatorOf', () => {
  it('reads the decimal point of each language', () => {
    expect(decimalSeparatorOf('en-US')).toBe('.')
    expect(decimalSeparatorOf('pt-BR')).toBe(',')
    expect(decimalSeparatorOf('es')).toBe(',')
  })
})
