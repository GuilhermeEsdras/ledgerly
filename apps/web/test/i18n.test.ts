import { describe, expect, it } from 'vitest'
import { en } from '../app/locales/en'
import { es } from '../app/locales/es'
import { ptBR } from '../app/locales/pt-BR'
import { ALL_ERROR_CODES } from '../app/shared/api/errors'
import { resolveLocale, translate } from '../app/utils/i18n'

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
  it('give Portuguese and Spanish the same keys and placeholders as English', () => {
    expect(entries(ptBR)).toEqual(entries(en))
    expect(entries(es)).toEqual(entries(en))
  })

  it('translate every error code the API and the client can produce', () => {
    for (const catalog of [en, ptBR, es]) {
      expect(Object.keys(catalog.errors).sort()).toEqual([...ALL_ERROR_CODES].sort())
    }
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
    expect(translate(es, 'actions.sent', { amount: 'US$5.00', name: 'Ada' })).toBe(
      'US$5.00 enviados a Ada',
    )
  })

  it('leaves unknown placeholders visible instead of printing "undefined"', () => {
    expect(translate(en, 'home.opened')).toBe('Account opened for {name}')
  })
})

describe('resolveLocale', () => {
  it.each([undefined, null, '', 'pt-PT', 'es-MX', 'fr-FR', { locale: 'pt-BR' }])(
    'defaults to English without a supported saved language (%j)',
    (cookie) => {
      expect(resolveLocale(cookie)).toBe('en')
    },
  )

  it.each(['en', 'pt-BR', 'es'])('restores the visitor’s saved %s choice', (cookie) => {
    expect(resolveLocale(cookie)).toBe(cookie)
  })
})
