import { describe, expect, it } from 'vitest'
import { en } from '../app/locales/en'
import { ptBR } from '../app/locales/pt-BR'
import { pickLocale, translate } from '../app/utils/i18n'

/** Every "a.b.c" path to a string in a catalog, with the placeholders it uses. */
function entries(node: object, prefix = ''): Map<string, string[]> {
  const found = new Map<string, string[]>()
  for (const [key, value] of Object.entries(node)) {
    const path = `${prefix}${key}`
    if (typeof value === 'string') {
      found.set(path, [...value.matchAll(/\{(\w+)\}/g)].map((match) => match[1]!).sort())
    } else {
      for (const [child, params] of entries(value as object, `${path}.`)) found.set(child, params)
    }
  }
  return found
}

describe('catalogs', () => {
  it('give Portuguese the same keys and placeholders as English', () => {
    expect(entries(ptBR)).toEqual(entries(en))
  })
})

describe('translate', () => {
  it('fills placeholders', () => {
    expect(translate(en, 'actions.sent', { amount: '$5.00', name: 'Ada' })).toBe(
      'Sent $5.00 to Ada',
    )
    expect(translate(ptBR, 'actions.sent', { amount: 'US$ 5,00', name: 'Ada' })).toBe(
      'US$ 5,00 enviados para Ada',
    )
  })

  it('leaves unknown placeholders visible instead of printing "undefined"', () => {
    expect(translate(en, 'home.opened')).toBe('Account opened for {name}')
  })
})

describe('pickLocale', () => {
  it('chooses Portuguese for any pt tag and English otherwise', () => {
    expect(pickLocale('pt-BR,pt;q=0.9,en;q=0.8')).toBe('pt-BR')
    expect(pickLocale('pt-PT')).toBe('pt-BR')
    expect(pickLocale('en-US,en;q=0.9')).toBe('en')
    expect(pickLocale('es-ES')).toBe('en')
    expect(pickLocale(undefined)).toBe('en')
  })
})
