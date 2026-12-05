/**
 * Shape of the in-app engineering docs (/ledgerly/docs). Each language fills the same shape,
 * so a section missing in one language is a TypeScript error, not a blank spot on the page.
 * The long form, with code and Mermaid diagrams, lives in docs/<lang>/ in the repository.
 */
export interface FileRef {
  /** Path from the repository root, e.g. "apps/api/app/domain/account.py". */
  path: string
  note: string
}

export interface DocsContent {
  title: string
  lead: string
  tocLabel: string
  repoLabel: string
  toc: { architecture: string; flow: string; principles: string; solid: string; stack: string; scale: string }

  architecture: {
    title: string
    lead: string
    /** From the center outwards. */
    layers: { name: string; path: string; role: string }[]
    rule: string
  }

  flow: { title: string; lead: string; steps: { title: string; text: string; path: string }[] }

  principles: {
    title: string
    lead: string
    items: { name: string; plain: string; where: FileRef[] }[]
  }

  solid: {
    title: string
    lead: string
    items: { letter: string; name: string; plain: string; where: FileRef }[]
  }

  stack: {
    title: string
    lead: string
    labels: { why: string; where: string; solves: string; usedBy: string; scale: string }
    items: {
      name: string
      why: string
      where: string
      snippet: string
      solves: string
      usedBy: string
      scale: string
    }[]
  }

  scale: { title: string; lead: string; items: { name: string; text: string }[]; note: string }
}
