import {computed} from 'vue'
import {LOCALES, type Locale, messages} from '~/i18n/messages'

/**
 * Message lookup and a remembered language, and nothing else.
 *
 * The locale lives in `useState` so the server and the client agree on the first
 * render, and in a cookie so the choice survives a reload. Reading the cookie
 * during SSR is what stops the page flashing English before switching to Thai.
 */

const isLocale = (v: unknown): v is Locale => LOCALES.includes(v as Locale)

/** walks `a.b.c` through a message object, returning undefined rather than throwing */
const lookup = (tree: unknown, path: string[]): unknown =>
    path.reduce<unknown>((node, key) => (
        node && typeof node === 'object' ? (node as Record<string, unknown>)[key] : undefined
    ), tree)

export function useI18n() {
    const cookie = useCookie<Locale>('sivakorn-locale', {
        maxAge: 60 * 60 * 24 * 365,
        sameSite: 'lax',
        path: '/'
    })

    const locale = useState<Locale>('locale', () => (isLocale(cookie.value) ? cookie.value : 'en'))

    const setLocale = (next: Locale) => {
        if (!isLocale(next)) return
        locale.value = next
        cookie.value = next
        if (import.meta.client) document.documentElement.lang = next
    }

    /**
     * `t('nav.home')`. An unknown key falls back to English, then to the key
     * itself — visible enough to notice in review, harmless enough to ship.
     */
    const t = (key: string): string => {
        const path = key.split('.')
        const hit = lookup(messages[locale.value], path) ?? lookup(messages.en, path)
        return typeof hit === 'string' ? hit : key
    }

    /**
     * Locale-keyed copy that lives beside the component that renders it.
     *
     * Page prose is not in `i18n/messages.ts` on purpose: a translation has to be
     * checked against its English, and a shared file puts a thousand lines between
     * the two. A component declares both branches together and picks one here.
     *
     * What must NOT be translated, and stays in English inside the `th` branch:
     * model ids, package names, version pins, branch names, JSON keys and metric
     * names. A Thai page that renames `natural_text` is worse than an English one.
     */
    const tm = <T>(dict: { en: T; th?: T }) => computed<T>(() => dict[locale.value] ?? dict.en)

    return {
        locale: computed(() => locale.value),
        locales: LOCALES,
        setLocale,
        t,
        tm
    }
}
