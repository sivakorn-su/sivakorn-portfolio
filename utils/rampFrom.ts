/**
 * Interpolate a colour ramp from whatever the page's own quiet surface is.
 *
 * Both heatmaps here were written to fade out to white, which is correct on a
 * white page and glows on a dark one. The fix is not a second hand-picked palette
 * but to treat the neutral end as "the surface", read it from the token, and mix
 * the saturated end towards it.
 */
type RGB = [number, number, number]

const CACHE = new Map<string, RGB>()

/** the surface a ramp fades into, read once per theme */
export function rampNeutral(token = 'surface-well', fallback: RGB = [255, 255, 255]): RGB {
    if (!import.meta.client) return fallback
    const raw = getComputedStyle(document.documentElement).getPropertyValue(`--c-${token}`).trim()
    if (!raw) return fallback
    const hit = CACHE.get(raw)
    if (hit) return hit
    const parts = raw.split(/\s+/).map(Number)
    const rgb: RGB = parts.length === 3 && parts.every(n => Number.isFinite(n))
        ? [parts[0], parts[1], parts[2]]
        : fallback
    CACHE.set(raw, rgb)
    return rgb
}

/** `k` of 0 is the neutral surface, 1 is the full colour */
export function mixFromNeutral(colour: RGB, k: number, neutral: RGB): string {
    const c = (i: number) => Math.round(neutral[i] + (colour[i] - neutral[i]) * k)
    return `rgb(${c(0)}, ${c(1)}, ${c(2)})`
}
