import type { RequestRecord } from '~/shared/api/client'

export interface RequestLogEntry extends RequestRecord {
  id: number
  at: number
}

const LIMIT = 12
let nextId = 1

/** The last requests this tab sent, newest first: shown in the "Under the hood" panel. */
export function useRequestLog() {
  const entries = useState<RequestLogEntry[]>('request-log', () => [])

  function record(request: RequestRecord): void {
    entries.value = [{ ...request, id: nextId++, at: Date.now() }, ...entries.value].slice(0, LIMIT)
  }

  return { entries, record }
}
