// https://nuxt.com/docs/api/configuration/nuxt-config
const BASE = '/ledgerly/'
const SITE_URL = 'https://lab.esdras.tech/ledgerly/'

// Where the API deployment lives (e.g. https://ledgerlyapi.vercel.app), read at build time.
// When set, this app forwards /ledgerly/api/* to it, so it also works on its own domain and not
// only behind the lab proxy. Locally it stays unset and Nitro's devProxy (below) is used.
// The config runs in Node, but the project ships no @types/node just for this one read.
declare const process: { env: Record<string, string | undefined> }
const apiOrigin = process.env.LEDGERLY_API_ORIGIN?.replace(/\/$/, '')

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  modules: ['@nuxt/eslint'],

  app: {
    // Served at lab.esdras.tech/ledgerly/ behind the lab proxy, so assets live under /ledgerly/_nuxt/.
    baseURL: BASE,
    // Classes live in assets/main.css (opacity + transform only, identity motion tokens).
    pageTransition: { name: 'page', mode: 'out-in' },
    layoutTransition: { name: 'layout', mode: 'out-in' },
    head: {
      // Title, description and <html lang> are set per language in app.vue.
      meta: [
        { name: 'theme-color', content: '#07080d' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { property: 'og:type', content: 'website' },
        { property: 'og:site_name', content: 'Ledgerly' },
        { property: 'og:url', content: SITE_URL },
        { property: 'og:image', content: `${SITE_URL}og.png` },
        { property: 'og:image:width', content: '1200' },
        { property: 'og:image:height', content: '630' },
        { name: 'twitter:card', content: 'summary_large_image' },
      ],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: `${BASE}favicon.svg` },
        { rel: 'icon', type: 'image/png', sizes: '32x32', href: `${BASE}favicon-32.png` },
        { rel: 'apple-touch-icon', href: `${BASE}apple-touch-icon.png` },
        { rel: 'preload', as: 'font', type: 'font/woff2', crossorigin: 'anonymous', href: `${BASE}fonts/geist-latin.woff2` },
        { rel: 'preload', as: 'font', type: 'font/woff2', crossorigin: 'anonymous', href: `${BASE}fonts/space-grotesk-latin.woff2` },
      ],
    },
  },

  css: ['~/assets/main.css'],

  // Shared UI in components/, feature UI next to its logic in features/<name>/components/.
  // Composables inside features are imported explicitly, so each page shows what it depends on.
  components: [
    { path: '~/components' },
    { path: '~/features', pathPrefix: false, extensions: ['vue'] },
  ],

  runtimeConfig: {
    public: {
      // Data is fetched in the browser only, on the same origin: the lab proxy or the route
      // rule below in production, Nitro's devProxy in local dev. No CORS needed either way.
      apiBase: '/ledgerly/api',
    },
  },

  // Route rules match paths without the baseURL, so '/api/**' here is /ledgerly/api/** outside.
  routeRules: apiOrigin ? { '/api/**': { proxy: `${apiOrigin}/ledgerly/api/**` } } : {},

  nitro: {
    devProxy: {
      // The API serves /ledgerly/api/* itself, so the prefix is kept when forwarding.
      '/ledgerly/api': { target: 'http://localhost:8000/ledgerly/api', changeOrigin: true },
    },
  },

  typescript: { strict: true },
})
