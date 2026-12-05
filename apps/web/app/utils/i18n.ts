import type { MessageKey, Messages } from '../locales/types'

const LOCALE_CODES = ['en', 'pt-BR', 'es'] as const
export type Locale = (typeof LOCALE_CODES)[number]

/** Restore an explicit language choice, otherwise render the first visit in English. */
export function resolveLocale(preference: unknown): Locale {
  return LOCALE_CODES.find((code) => code === preference) ?? 'en'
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
