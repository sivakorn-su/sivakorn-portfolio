import type {Config} from 'tailwindcss'

/**
 * Semantic colours, every one of them resolving to a token in
 * `assets/css/tokens.css`. Templates then say what a colour is FOR — `bg-surface`,
 * `text-ink-muted` — and the theme decides what that means, exactly as the scoped
 * <style> blocks already do through `var(--…)`.
 *
 * `darkMode` is left alone: @nuxt/ui already sets it to "class", and it installs
 * @nuxtjs/color-mode with `classSuffix: ''`, so the class on <html> is `dark` and
 * both halves of the system key off the same thing.
 *
 * Each token is stored twice in tokens.css: as bare `r g b` channels (`--c-surface`)
 * and as a ready colour derived from them (`--surface`). Scoped <style> blocks use
 * the second; Tailwind uses the first, which is what lets an opacity modifier work
 * — `bg-surface/90` in the header is a real use of it.
 */
export default <Partial<Config>>{
    theme: {
        extend: {
            colors: {
                surface: 'rgb(var(--c-surface) / <alpha-value>)',
                'surface-sunken': 'rgb(var(--c-surface-sunken) / <alpha-value>)',
                'surface-well': 'rgb(var(--c-surface-well) / <alpha-value>)',
                page: 'rgb(var(--c-bg) / <alpha-value>)',

                line: 'rgb(var(--c-border) / <alpha-value>)',
                'line-soft': 'rgb(var(--c-border-soft) / <alpha-value>)',
                'line-strong': 'rgb(var(--c-border-strong) / <alpha-value>)',

                ink: 'rgb(var(--c-ink) / <alpha-value>)',
                'ink-2': 'rgb(var(--c-ink-2) / <alpha-value>)',
                'ink-muted': 'rgb(var(--c-ink-muted) / <alpha-value>)',
                'ink-dim': 'rgb(var(--c-ink-dim) / <alpha-value>)',
                'ink-faint': 'rgb(var(--c-ink-faint) / <alpha-value>)',
                'on-solid': 'rgb(var(--c-on-solid) / <alpha-value>)',

                accent: 'rgb(var(--c-accent-text) / <alpha-value>)',
                'accent-link': 'rgb(var(--c-accent-link) / <alpha-value>)',
                'accent-solid': 'rgb(var(--c-accent-solid) / <alpha-value>)',
                'accent-line': 'rgb(var(--c-accent-line) / <alpha-value>)',
                'accent-fill': 'rgb(var(--c-accent-fill) / <alpha-value>)',
                'accent-fill-soft': 'rgb(var(--c-accent-fill-soft) / <alpha-value>)',

                warn: 'rgb(var(--c-warn-text) / <alpha-value>)',
                'warn-solid': 'rgb(var(--c-warn-solid) / <alpha-value>)',
                'warn-fill': 'rgb(var(--c-warn-fill) / <alpha-value>)',

                info: 'rgb(var(--c-info-text) / <alpha-value>)',
                'info-solid': 'rgb(var(--c-info-solid) / <alpha-value>)',
                'info-solid-soft': 'rgb(var(--c-info-solid-soft) / <alpha-value>)',
                'info-line': 'rgb(var(--c-info-line) / <alpha-value>)',
                'info-fill': 'rgb(var(--c-info-fill) / <alpha-value>)',

                ok: 'rgb(var(--c-ok-text) / <alpha-value>)',
                'ok-solid': 'rgb(var(--c-ok-solid) / <alpha-value>)'
            }
        }
    }
}
