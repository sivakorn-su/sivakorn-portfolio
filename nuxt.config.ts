// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
    compatibilityDate: '2024-11-01',
    css: ['~/assets/css/tokens.css', '~/assets/css/reveal.css'],
    // follow the operating system by default, and remember an explicit choice.
    // @nuxt/ui installs @nuxtjs/color-mode with classSuffix: '', so the class on
    // <html> is exactly `dark` — which is what tokens.css and Tailwind both key on
    colorMode: {
        preference: 'system',
        fallback: 'light',
        storageKey: 'sivakorn-theme'
    },
    
    build: {
        transpile: ['gsap']
    },
    runtimeConfig: {
        apiKey: process.env.NUXT_API_KEY,
        public: {
            apiKey: process.env.NUXT_PUBLIC_GOOGLE_API_KEY || 'AIzaSyAIxctcXtvca-6BeBaC22gVTPofmMLYFTw'
        }
    },
    devtools: {enabled: true},
    modules: ['@nuxt/ui', '@nuxtjs/tailwindcss','@pinia/nuxt']
})