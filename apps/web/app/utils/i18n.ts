import type { MessageKey, Messages } from '../locales/types'

/** Portuguese for any "pt" language tag, English for everything else. */
export function pickLocale(acceptLanguage: string | undefined): 'en' | 'pt-BR' {
  const first = acceptLanguage?.split(',')[0]?.trim().toLowerCase() ?? ''
  return first.startsWith('pt') ? 'pt-BR' : 'en'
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
