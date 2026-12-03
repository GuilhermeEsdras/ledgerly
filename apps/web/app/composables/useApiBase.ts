/**
 * Base URL for API calls.
 * - On the server (SSR): the API deployment URL, called directly.
 * - In the browser: a same-origin path, forwarded by the lab proxy (prod) or Nitro devProxy (dev).
 */
export function useApiBase(): string {
  const config = useRuntimeConfig()
  return import.meta.server ? config.apiBaseServer : config.public.apiBase
}
