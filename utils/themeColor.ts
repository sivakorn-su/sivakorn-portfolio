/**
 * Read a design token as a real colour string.
 *
 * Needed wherever a colour has to be handed to something that cannot resolve
 * `var(--…)` itself: a GSAP tween, a Three.js material, a canvas. CSS handles
 * every other case and should be preferred — a value read here is a snapshot,
 * and goes stale when the theme changes unless the caller re-reads it.
 */
export function themeColor(token: string, fallback = '#000'): string {
    if (!import.meta.client) return fallback
    const v = getComputedStyle(document.documentElement).getPropertyValue(`--${token}`).trim()
    return v || fallback
}
