import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'
import type {DirectiveBinding} from 'vue'

/**
 * v-reveal — scroll-triggered entrance animations, in the same language as the
 * intro splash: things rise up out of a mask on a short stagger.
 *
 *   v-reveal                        the element itself
 *   v-reveal:stagger                its direct children, cascading
 *   v-reveal:words                  its text, one masked word at a time
 *   v-reveal:wipe                   an image/figure wiped open from the bottom
 *   v-reveal:stagger="{each: .12}"  any of the above, tuned
 *
 * Options: y, x, scale, delay, each, duration, start, clear.
 * `clear` strips the inline styles afterwards, for elements whose own JS owns
 * `style.transform` once the reveal is done (the tilting project cards).
 */

type Options = {
  y?: number
  x?: number
  scale?: number
  delay?: number
  each?: number
  duration?: number
  start?: string
  clear?: boolean
}

const DEFAULTS: Required<Omit<Options, 'clear'>> & { clear: boolean } = {
  y: 28,
  x: 0,
  scale: 1,
  delay: 0,
  each: 0.09,
  duration: 0.9,
  start: 'top 86%',
  clear: false
}

/**
 * The splash owns the screen on a first visit — hold everything until it goes.
 * Returns a canceller so an element unmounted mid-splash drops its listener.
 */
const whenIntroDone = (run: () => void): (() => void) => {
  if (document.documentElement.dataset.intro !== 'running') {
    run()
    return () => {}
  }
  const onDone = () => {
    window.removeEventListener('intro:done', onDone)
    run()
  }
  window.addEventListener('intro:done', onDone)
  return () => window.removeEventListener('intro:done', onDone)
}

/**
 * Triggers built after the splash has been torn out of the DOM are measuring a
 * layout that just changed, so they need a refresh — batched into one per frame
 * however many elements ask for it.
 */
let refreshQueued = false
const queueRefresh = () => {
  if (refreshQueued) return
  refreshQueued = true
  // setTimeout rather than rAF: background tabs throttle rAF, and a reveal that
  // never measures is a section stuck invisible
  setTimeout(() => {
    refreshQueued = false
    ScrollTrigger.refresh()
  }, 0)
}

/**
 * Rebuild the element as one mask per word. Only safe when the element holds
 * nothing but text — anything with child elements (an emoji span, a link) is
 * left alone and revealed as a whole instead.
 */
const splitIntoWords = (el: HTMLElement): HTMLElement[] | null => {
  if (el.children.length > 0) return null

  const text = (el.textContent ?? '').trim()
  if (!text) return null

  el.setAttribute('aria-label', text)
  el.textContent = ''

  const words: HTMLElement[] = []
  text.split(/(\s+)/).forEach((part) => {
    if (!part.trim()) {
      // verbatim, not a plain space: these headings space their emoji with
      // &nbsp; runs, and \s matches U+00A0 so collapsing them retypesets them
      el.appendChild(document.createTextNode(part))
      return
    }
    const clip = document.createElement('span')
    clip.className = 'reveal-clip'
    clip.setAttribute('aria-hidden', 'true')

    const word = document.createElement('span')
    word.className = 'reveal-word'
    word.textContent = part

    clip.appendChild(word)
    el.appendChild(clip)
    words.push(word)
  })

  // Thai does not put spaces between words, so a Thai heading splits into one
  // piece — and one unbreakable piece inside an overflow:hidden clip cannot wrap,
  // which pushes a long heading off the side of the page. Below two pieces there
  // is nothing to stagger anyway, so undo the split and let the caller fall back
  // to revealing the element whole.
  if (words.length < 2) {
    el.textContent = text
    el.removeAttribute('aria-label')
    return null
  }

  return words
}

export default defineNuxtPlugin((nuxtApp) => {
  if (import.meta.client) gsap.registerPlugin(ScrollTrigger)

  nuxtApp.vueApp.directive('reveal', {
    mounted(el: HTMLElement, binding: DirectiveBinding<Options | undefined>) {
      if (!import.meta.client) return

      const o = {...DEFAULTS, ...(binding.value ?? {})}
      const mode = binding.arg ?? 'self'

      let targets: HTMLElement[] = [el]
      // the split can decline (a language without word spaces), in which case
      // this stops being a word reveal and becomes an ordinary one
      let effective = mode
      if (mode === 'stagger') {
        targets = [...el.children] as HTMLElement[]
      } else if (mode === 'words') {
        const words = splitIntoWords(el)
        if (words) {
          targets = words
        } else {
          effective = 'self'
        }
      }
      if (!targets.length) return

      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

      // words ride up out of their mask, figures wipe open from the bottom,
      // everything else just rises into place
      const from =
        effective === 'words' ? {yPercent: 130, autoAlpha: 1}
        : effective === 'wipe' ? {clipPath: 'inset(0% 0% 100% 0%)', scale: 1.06, autoAlpha: 1}
        : {y: o.y, x: o.x, scale: o.scale, autoAlpha: 0}

      // hidden immediately, so nothing is briefly visible before its trigger
      gsap.set(targets, o.clear ? {...from, transition: 'none'} : from)

      // built inside whenIntroDone, so the context is created there too —
      // otherwise it would not collect (and could not revert) the tween
      const cancel = whenIntroDone(() => {
        ;(el as any).__revealCtx = gsap.context(() => {
          const tween: Record<string, unknown> = {
            y: 0,
            x: 0,
            scale: 1,
            yPercent: 0,
            autoAlpha: 1,
            duration: o.duration,
            delay: o.delay,
            stagger: o.each,
            ease: mode === 'wipe' ? 'power2.inOut' : 'power3.out',
            clearProps: o.clear ? 'all' : ''
          }
          if (mode === 'wipe') tween.clipPath = 'inset(0% 0% 0% 0%)'

          const rect = el.getBoundingClientRect()

          // Zero-sized means an ancestor is display:none — the hidden half of a
          // responsive pair. Leave it in its natural state; the visible half of
          // the pair carries the animation at that breakpoint.
          if (!rect.width && !rect.height) {
            gsap.set(targets, {clearProps: 'all'})
            return
          }

          // Anything already on screen plays straight away, rather than relying
          // on a ScrollTrigger created past its own start point.
          if (rect.top < window.innerHeight * 0.95) {
            gsap.to(targets, tween)
            return
          }

          gsap.to(targets, {
            ...tween,
            scrollTrigger: {trigger: el, start: o.start, once: true}
          })
          queueRefresh()
        }, el)
      })

      ;(el as any).__revealCancel = cancel
    },

    unmounted(el: HTMLElement) {
      ;(el as any).__revealCancel?.()
      ;(el as any).__revealCtx?.revert()
      delete (el as any).__revealCancel
      delete (el as any).__revealCtx
    }
  })
})
