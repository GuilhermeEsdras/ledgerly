import type { Locale } from '~/utils/i18n'
import { docsEn } from './content/en'
import { docsEs } from './content/es'
import { docsPtBR } from './content/pt-BR'
import type { DocsContent } from './content/types'

const CONTENT: Record<Locale, DocsContent> = { en: docsEn, 'pt-BR': docsPtBR, es: docsEs }

export const REPOSITORY_URL = 'https://github.com/GuilhermeEsdras/ledgerly'

/** Link to a file or folder of the repository on GitHub. */
export function repoLink(path: string): string {
  const kind = path.endsWith('/') ? 'tree' : 'blob'
  return `${REPOSITORY_URL}/${kind}/main/${path.replace(/\/$/, '')}`
}

/** The long-form docs folder for a language in the repository. */
export const DOCS_FOLDER: Record<Locale, string> = { en: 'docs/en/', 'pt-BR': 'docs/pt-BR/', es: 'docs/es/' }

/** The engineering docs in the visitor's language. */
export function useDocsContent() {
  const { locale } = useI18n()
  return {
    content: computed(() => CONTENT[locale.value]),
    folder: computed(() => DOCS_FOLDER[locale.value]),
  }
}
