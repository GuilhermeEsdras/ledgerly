// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  modules: ['@nuxt/eslint'],

  app: {
    // Served at lab.esdras.tech/wallet/ behind the lab proxy, so assets live under /wallet/_nuxt/.
    baseURL: '/wallet/',
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      title: 'Mini Wallet',
      htmlAttrs: { lang: 'en' },
      meta: [
        {
          name: 'description',
          content:
            'A small digital wallet built with Nuxt, FastAPI and PostgreSQL: accounts, deposits, withdrawals and transfers with idempotent writes and row locking.',
        },
        { name: 'theme-color', content: '#07080d' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
      ],
    },
  },

  css: ['~/assets/main.css'],

  runtimeConfig: {
    // SSR requests go straight to the API deployment (no proxy on the server side).
    // Production: NUXT_API_BASE_SERVER=https://<your-api>.vercel.app/wallet/api
    apiBaseServer: 'http://localhost:8000/wallet/api',
    public: {
      // Browser requests stay on the same origin: the lab proxy in production,
      // Nitro's devProxy below in local dev. No CORS needed either way.
      apiBase: '/wallet/api',
    },
  },

  nitro: {
    devProxy: {
      // The API serves /wallet/api/* itself, so the prefix is kept when forwarding.
      '/wallet/api': { target: 'http://localhost:8000/wallet/api', changeOrigin: true },
    },
  },

  typescript: { strict: true },
})
