import type { MessageKey, Messages } from '../locales/types'

export const LOCALE_CODES = ['en', 'pt-BR', 'es'] as const
export type Locale = (typeof LOCALE_CODES)[number]

/**
 * The first supported language in an Accept-Language list (or navigator.languages joined by
 * commas): Portuguese for any "pt" tag, Spanish for any "es" tag, English otherwise.
 */
export function pickLocale(acceptLanguage: string | undefined): Locale {
  const tags = (acceptLanguage ?? '')
    .split(',')
    .map((part) => part.split(';')[0]!.trim().toLowerCase())
    .filter(Boolean)
  for (const tag of tags) {
    if (tag.startsWith('pt')) return 'pt-BR'
    if (tag.startsWith('es')) return 'es'
    if (tag.startsWith('en')) return 'en'
  }
  return 'en'
}

/** Look up a dotted key and fill `{name}` placeholders. */
export function translate(
  messages: Messages,
  key: MessageKey,
  params: Record<string, string | number> = {},
): string {
  const value = key
    .split('.')
    .reduce<unknown>((node, part) => (node as Record<string, unknown>)?.[part], messages)
  if (typeof value !== 'string') return key
  return value.replace(/\{(\w+)\}/g, (match, name: string) =>
    name in params ? String(params[name]) : match,
  )
}
