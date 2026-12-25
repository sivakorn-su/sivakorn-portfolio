/**
 * Keeps <html lang> in step with the chosen locale.
 *
 * Not cosmetic: the lang attribute is what a screen reader picks a voice from,
 * and what a browser's translate prompt reads. Set on the client after hydration
 * so it cannot cause a server/client attribute mismatch.
 */
export default defineNuxtPlugin(() => {
    const {locale} = useI18n()
    watch(locale, (l) => {
        document.documentElement.lang = l
    }, {immediate: true})
})
