import { describe, expect, it } from 'vitest'
import { formatCents } from '../app/utils/money'

describe('formatCents', () => {
  it('formats cents as currency', () => {
    expect(formatCents(12345)).toBe('$123.45')
    expect(formatCents(0)).toBe('$0.00')
    expect(formatCents(-500)).toBe('-$5.00')
  })

  it('supports other currencies and locales', () => {
    expect(formatCents(12345, 'BRL', 'pt-BR')).toBe('R$ 123,45')
  })

  it('rejects non-integer amounts', () => {
    expect(() => formatCents(10.5)).toThrow(TypeError)
  })
})
