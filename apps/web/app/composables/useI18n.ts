import { en } from '~/locales/en'
import { es } from '~/locales/es'
import { ptBR } from '~/locales/pt-BR'
import type { MessageKey, Messages } from '~/locales/types'
import { ApiError } from '~/shared/api/errors'
import { API_LIMITS } from '~/types/api-contract'
import { LOCALE_CODES, type Locale, pickLocale, translate } from '~/utils/i18n'
import { formatCents } from '~/utils/money'


export const LOCALES = [
  { code: 'en', label: 'English', short: 'EN', intl: 'en-US' },
  { code: 'pt-BR', label: 'Português', short: 'PT', intl: 'pt-BR' },
  { code: 'es', label: 'Español', short: 'ES', intl: 'es' },
] as const satisfies readonly { code: Locale; label: string; short: string; intl: string }[]

const CATALOGS: Record<Locale, Messages> = { en, 'pt-BR': ptBR, es }
const COOKIE = 'ledgerly_locale'

function isLocale(value: unknown): value is Locale {
  return LOCALE_CODES.includes(value as Locale)
}

/**
 * The visitor's language: a saved choice (cookie) or else the browser's Accept-Language.
 * Both are readable during server rendering, so the server and the browser render the same text.
 */
export function useI18n() {
  const cookie = useCookie<string | undefined>(COOKIE, {
    maxAge: 60 * 60 * 24 * 365,
    sameSite: 'lax',
    path: '/',
  })
  const headers = useRequestHeaders(['accept-language'])
  const locale = useState<Locale>('locale', () => {
    if (isLocale(cookie.value)) return cookie.value
    if (import.meta.server) return pickLocale(headers['accept-language'])
    return pickLocale(navigator.languages?.join(',') || navigator.language)
  })

  const intl = computed(() => LOCALES.find((item) => item.code === locale.value)!.intl)

  function setLocale(next: Locale) {
    locale.value = next
    cookie.value = next
  }

  function t(key: MessageKey, params?: Record<string, string | number>): string {
    return translate(CATALOGS[locale.value], key, params)
  }

  /** Integer cents as US dollars, written the way the current language writes numbers. */
  function money(cents: number): string {
    return formatCents(cents, 'USD', intl.value)
  }

  /** A failure explained in the visitor's language. Every API error code has a translation. */
  function describeError(error: unknown): string {
    const code = error instanceof ApiError ? error.code : 'unexpected_error'
    return t(`errors.${code}`, { max: API_LIMITS.ownerNameMaxLength })
  }

  return { locale, intl, setLocale, t, money, describeError }
}
