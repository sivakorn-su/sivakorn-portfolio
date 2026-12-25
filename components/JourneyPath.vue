<script lang="ts" setup>
import {computed, onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'
import {MotionPathPlugin} from 'gsap/MotionPathPlugin'
import {DrawSVGPlugin} from 'gsap/DrawSVGPlugin'

/**
 * A journey down the page, built the way GSAP's motionPath waypoints demo is.
 *
 * Stops are real elements at real positions, alternating sides down a tall
 * stage. Their measured centres, minus the travelling token's own centre, become
 * the `path` array, and `curviness` turns the corners into a curve. The same
 * array goes through MotionPathPlugin.arrayToRawPath, so the line drawn
 * underneath is exactly the curve the token follows.
 *
 * Nothing is pinned. The page scrolls normally and the token is scrubbed along
 * as it goes, which is what makes the gap between two stops read as distance
 * travelled rather than as one card replacing another.
 *
 * Everything is measured, so it is rebuilt on resize. Below the breakpoint, and
 * under reduced motion, it is a plain stacked list of the same cards.
 */

type Prim =
    | { t: 'path'; d: string }
    | { t: 'circle'; cx: number; cy: number; r: number }
    | { t: 'line'; x1: number; y1: number; x2: number; y2: number }

type Stop = {
  icon: string
  tag: string
  title: string
  meta?: string
  body?: string
  points?: string[]
}

const props = withDefaults(defineProps<{
  stops: Stop[]
  hint?: string
  accent?: 'violet' | 'amber'
  /** viewport heights of travel per stop; the demo spends roughly half a screen each */
  pace?: number
}>(), {
  hint: '',
  accent: 'violet',
  pace: 50
})

const {t} = useI18n()

/** callers own their stops and normally their hint; this is the fallback */
const hintText = computed(() => props.hint || t('common.scrollHint'))

/** line icons drawn in a 24x24 box, stroked so one rule styles them all */
const ICONS: Record<string, Prim[]> = {
  chat: [
    {t: 'path', d: 'M3.5 4.5h17v11.5H10l-6.5 4.5V4.5z'},
    {t: 'line', x1: 7.5, y1: 9, x2: 16.5, y2: 9},
    {t: 'line', x1: 7.5, y1: 12.5, x2: 13, y2: 12.5}
  ],
  credit: [
    {t: 'path', d: 'M3 5.5h18v13H3z'},
    {t: 'line', x1: 3, y1: 9.5, x2: 21, y2: 9.5},
    {t: 'line', x1: 6.5, y1: 14.5, x2: 11.5, y2: 14.5}
  ],
  vector: [
    {t: 'circle', cx: 6, cy: 7, r: 1.6}, {t: 'circle', cx: 12, cy: 7, r: 1.6},
    {t: 'circle', cx: 18, cy: 7, r: 1.6}, {t: 'circle', cx: 6, cy: 12, r: 1.6},
    {t: 'circle', cx: 12, cy: 12, r: 1.6}, {t: 'circle', cx: 18, cy: 12, r: 1.6},
    {t: 'circle', cx: 6, cy: 17, r: 1.6}, {t: 'circle', cx: 12, cy: 17, r: 1.6},
    {t: 'circle', cx: 18, cy: 17, r: 1.6}
  ],
  search: [
    {t: 'circle', cx: 10.8, cy: 10.8, r: 6.3},
    {t: 'line', x1: 15.4, y1: 15.4, x2: 20.5, y2: 20.5}
  ],
  prompt: [
    {t: 'path', d: 'M9 3.5H7.5a2 2 0 0 0-2 2V9a2.5 2.5 0 0 1-2.5 2.5v1A2.5 2.5 0 0 1 5.5 15v3.5a2 2 0 0 0 2 2H9'},
    {t: 'path', d: 'M15 3.5h1.5a2 2 0 0 1 2 2V9a2.5 2.5 0 0 0 2.5 2.5v1A2.5 2.5 0 0 0 18.5 15v3.5a2 2 0 0 1-2 2H15'},
    {t: 'line', x1: 10.5, y1: 12, x2: 13.5, y2: 12}
  ],
  chip: [
    {t: 'path', d: 'M6.5 6.5h11v11h-11z'},
    {t: 'path', d: 'M10 10h4v4h-4z'},
    {t: 'line', x1: 9.5, y1: 6.5, x2: 9.5, y2: 3.2},
    {t: 'line', x1: 14.5, y1: 6.5, x2: 14.5, y2: 3.2},
    {t: 'line', x1: 9.5, y1: 17.5, x2: 9.5, y2: 20.8},
    {t: 'line', x1: 14.5, y1: 17.5, x2: 14.5, y2: 20.8},
    {t: 'line', x1: 6.5, y1: 9.5, x2: 3.2, y2: 9.5},
    {t: 'line', x1: 17.5, y1: 14.5, x2: 20.8, y2: 14.5}
  ],
  cap: [
    {t: 'path', d: 'M2.5 8.5 12 4l9.5 4.5L12 13 2.5 8.5z'},
    {t: 'path', d: 'M6.5 10.5V16c0 1.7 2.5 3 5.5 3s5.5-1.3 5.5-3v-5.5'},
    {t: 'line', x1: 21.5, y1: 8.5, x2: 21.5, y2: 14}
  ],
  flask: [
    {t: 'path', d: 'M9.5 3v6.2L4.3 18a2 2 0 0 0 1.7 3h12a2 2 0 0 0 1.7-3l-5.2-8.8V3'},
    {t: 'line', x1: 8, y1: 3, x2: 16, y2: 3},
    {t: 'line', x1: 7, y1: 14.5, x2: 17, y2: 14.5}
  ],
  building: [
    {t: 'path', d: 'M4 21V6.5L13 3v18'},
    {t: 'path', d: 'M13 10h7v11'},
    {t: 'line', x1: 7.5, y1: 8.5, x2: 9.5, y2: 8.5},
    {t: 'line', x1: 7.5, y1: 13, x2: 9.5, y2: 13},
    {t: 'line', x1: 7.5, y1: 17.5, x2: 9.5, y2: 17.5},
    {t: 'line', x1: 16, y1: 14.5, x2: 17.5, y2: 14.5}
  ],
  braces: [
    {t: 'path', d: 'M8.5 3.5H7a2 2 0 0 0-2 2V9a2.5 2.5 0 0 1-2.5 2.5v1A2.5 2.5 0 0 1 5 15v3.5a2 2 0 0 0 2 2h1.5'},
    {t: 'path', d: 'M15.5 3.5H17a2 2 0 0 1 2 2V9a2.5 2.5 0 0 0 2.5 2.5v1A2.5 2.5 0 0 0 19 15v3.5a2 2 0 0 1-2 2h-1.5'}
  ],
  rocket: [
    {t: 'path', d: 'M12 2.5c3.4 2.4 5 5.9 5 9.5l-2.5 4h-5L7 12c0-3.6 1.6-7.1 5-9.5z'},
    {t: 'circle', cx: 12, cy: 10, r: 2.2},
    {t: 'path', d: 'M9.5 17.5 8 21l3-1.2M14.5 17.5 16 21l-3-1.2'}
  ]
}

/** placed by index, alternating sides, the way the demo staggers its containers */
const placed = computed(() =>
    props.stops.map((stop, i) => ({
      ...stop,
      left: i % 2 === 0 ? 3 : 48,
      top: props.stops.length > 1 ? 1 + (i * 90) / (props.stops.length - 1) : 1
    }))
)

const stageHeight = computed(() => `${props.stops.length * props.pace}vh`)

const root = ref<HTMLElement | null>(null)
const guide = ref('')
const viewBox = ref('0 0 100 100')

let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger, MotionPathPlugin, DrawSVGPlugin)

  // Children mount before parents, so this runs before layouts/default.vue has
  // created ScrollSmoother; measuring now would measure a pre-smoother layout.
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return

    mm = gsap.matchMedia()

    mm.add('(min-width: 900px) and (prefers-reduced-motion: no-preference)', () => {
      el.classList.add('is-live')

      const stage = el.querySelector<HTMLElement>('.jp__stage')!
      const token = el.querySelector<HTMLElement>('.jp__token')!
      const anchors = gsap.utils.toArray<HTMLElement>('.jp__anchor', el)
      const cards = gsap.utils.toArray<HTMLElement>('.jp__stop', el)
      const endEl = el.querySelector<HTMLElement>('.jp__end')!
      const last = props.stops.length - 1

      let ctx: gsap.Context | null = null
      let raf = 0

      const build = () => {
        ctx?.revert()

        ctx = gsap.context(() => {
          const box = stage.getBoundingClientRect()
          viewBox.value = `0 0 ${box.width} ${box.height}`

          const centre = (node: HTMLElement) => {
            const r = node.getBoundingClientRect()
            return {x: r.left + r.width / 2 - box.left, y: r.top + r.height / 2 - box.top}
          }

          // the demo's shape: every stop but the first, as offsets from where the
          // traveller already sits
          const start = centre(token)
          const abs = anchors.map(centre)
          const path = abs.slice(1).map(p => ({x: p.x - start.x, y: p.y - start.y}))

          const raw = MotionPathPlugin.arrayToRawPath([start, ...abs.slice(1)], {curviness: 1.5})
          guide.value = MotionPathPlugin.rawPathToString(raw)

          const tl = gsap.timeline({
            scrollTrigger: {
              trigger: cards[0],
              start: 'clamp(top center)',
              endTrigger: endEl,
              end: 'clamp(top center)',
              scrub: 1,
              invalidateOnRefresh: true
            }
          })

          tl.to(token, {duration: 1, ease: 'none', motionPath: {path, curviness: 1.5}}, 0)
            .fromTo('.jp__line', {drawSVG: '0%'}, {drawSVG: '100%', ease: 'none', duration: 1}, 0)

          // a stop wakes just before the token reaches it
          cards.forEach((card, i) => {
            tl.to(card, {'--on': 1, duration: 0.08, ease: 'none'}, Math.max(0, i / last - 0.05))
          })
        }, el)
      }

      build()

      // every number above came from a measurement, so a resize invalidates them
      const onResize = () => {
        cancelAnimationFrame(raf)
        raf = requestAnimationFrame(build)
      }
      window.addEventListener('resize', onResize)

      setTimeout(() => ScrollTrigger.refresh(), 0)

      return () => {
        window.removeEventListener('resize', onResize)
        cancelAnimationFrame(raf)
        ctx?.revert()
        el.classList.remove('is-live')
      }
    })
  }, 0)
})

onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
  mm?.revert()
  mm = null
})
</script>

<template>
  <div ref="root" :class="['jp', `jp--${accent}`]">
    <p class="jp__hint">{{ hintText }}</p>

    <div :style="{ '--stage-h': stageHeight }" class="jp__stage">
      <svg :viewBox="viewBox" aria-hidden="true" class="jp__svg">
        <path :d="guide" class="jp__line"/>
      </svg>

      <article
          v-for="(stop, i) in placed"
          :key="stop.title"
          :style="{ left: stop.left + '%', top: stop.top + '%' }"
          class="jp__stop"
      >
        <span aria-hidden="true" class="jp__anchor"><i></i></span>

        <div class="jp__head">
          <span aria-hidden="true" class="jp__icon">
            <svg viewBox="0 0 24 24">
              <template v-for="(p, pi) in (ICONS[stop.icon] ?? [])" :key="pi">
                <path v-if="p.t === 'path'" :d="p.d"/>
                <circle v-else-if="p.t === 'circle'" :cx="p.cx" :cy="p.cy" :r="p.r"/>
                <line v-else :x1="p.x1" :x2="p.x2" :y1="p.y1" :y2="p.y2"/>
              </template>
            </svg>
          </span>
          <span class="jp__meta">
            <span class="jp__num">{{ String(i + 1).padStart(2, '0') }}</span>
            <span class="jp__tag">{{ stop.tag }}</span>
          </span>
        </div>

        <h3 class="jp__title">{{ stop.title }}</h3>
        <p v-if="stop.meta" class="jp__period">{{ stop.meta }}</p>
        <p v-if="stop.body" class="jp__body">{{ stop.body }}</p>
        <ul v-if="stop.points" class="jp__points">
          <li v-for="point in stop.points" :key="point">{{ point }}</li>
        </ul>
      </article>

      <span
          :style="{ left: placed[0].left + '%', top: `calc(${placed[0].top}% + 2.75rem)` }"
          aria-hidden="true"
          class="jp__token"
      >
        <svg viewBox="0 0 24 24">
          <path d="M12 3.5 5 7v6c0 4.2 2.9 6.8 7 7.5 4.1-.7 7-3.3 7-7.5V7l-7-3.5z"/>
        </svg>
      </span>
    </div>

    <div aria-hidden="true" class="jp__end"></div>
  </div>
</template>

<style scoped>
.jp {
  --accent: var(--accent-link);
  --accent-soft: var(--accent-dim);
  --accent-wash: var(--accent-fill-soft);
  margin-bottom: 2rem;
}

.jp--amber {
  --accent: var(--warn-icon);
  --accent-soft: var(--warn-dim);
  --accent-wash: var(--warn-fill-soft);
}

.jp__hint {
  display: none;
  margin: 0 0 1.2rem;
  font-size: 0.74rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-faint);
}

/* the stacked form, which is also what a phone and reduced motion get */
.jp__stage {
  position: relative;
  display: grid;
  gap: 0.85rem;
}

.jp__svg {
  display: none;
}

.jp__line {
  fill: none;
  stroke: var(--accent-soft);
  stroke-width: 2.5;
  stroke-linecap: round;
}

.jp__stop {
  --on: 1;
  /* the inline left/top that place a stop on the tall stage are still on the
     element here; static is what makes an offset property inert, where relative
     would shift each card out of the stacked column */
  position: static;
  background: var(--surface);
  border: 1px solid var(--surface-well);
  border-radius: 0.9rem;
  padding: 1.15rem 1.3rem 1.35rem;
}

.jp__anchor {
  display: none;
}

.jp__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.7rem;
}

.jp__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.7rem;
  height: 2.7rem;
  border-radius: 0.7rem;
  background: var(--accent-wash);
}

.jp__icon svg {
  width: 1.5rem;
  height: 1.5rem;
  fill: none;
  stroke: var(--accent);
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.jp__meta {
  text-align: right;
  line-height: 1.3;
}

.jp__num {
  display: block;
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--border-strong);
  font-variant-numeric: tabular-nums;
}

.jp__tag {
  display: block;
  font-size: 0.7rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--ink-faint);
}

.jp__title {
  margin: 0 0 0.25rem;
  font-size: 1.15rem;
  font-weight: 600;
  color: var(--ink);
}

.jp__period {
  margin: 0 0 0.5rem;
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--accent);
}

.jp__body {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.jp__points {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.45rem;
}

.jp__points li {
  position: relative;
  padding-left: 0.95rem;
  font-size: 0.86rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.jp__points li::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0.6rem;
  width: 5px;
  height: 5px;
  border-radius: 999px;
  background: var(--accent-soft);
}

.jp__end {
  height: 1px;
}

/* ---- the travelling form ------------------------------------------------ */

.jp.is-live .jp__hint {
  display: block;
}

.jp.is-live .jp__stage {
  display: block;
  /* roughly half a screen of travel per stop, as the demo spends */
  height: var(--stage-h);
}

.jp.is-live .jp__svg {
  display: block;
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: visible;
  pointer-events: none;
}

.jp.is-live .jp__stop {
  --on: 0;
  position: absolute;
  width: 44%;
  box-shadow: 0 20px 44px -34px rgb(var(--c-ink) / 0.55);
  /* asleep until the token is nearly on it */
  opacity: calc(0.32 + var(--on) * 0.68);
}

.jp.is-live .jp__anchor {
  display: block;
  position: absolute;
  left: -0.7rem;
  top: 2.05rem;
  width: 1.4rem;
  height: 1.4rem;
}

.jp__anchor i {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  border: 2px solid var(--accent-soft);
  background: var(--surface);
  box-shadow: 0 0 0 calc(var(--on) * 7px) rgb(var(--c-accent-link) / 0.13);
}

.jp__token {
  display: none;
  position: absolute;
  /* centred on the first stop's anchor, which hangs half its width left of the
     card, so its centre sits on the card's own left edge */
  margin: -1.15rem 0 0 -1.15rem;
  place-items: center;
  width: 2.3rem;
  height: 2.3rem;
  border-radius: 999px;
  background: var(--accent);
  box-shadow: 0 10px 24px -12px rgb(var(--c-accent-link) / 0.95);
  z-index: 3;
}

.jp__token svg {
  width: 1.15rem;
  height: 1.15rem;
  fill: none;
  stroke: var(--on-solid);
  stroke-width: 2;
  stroke-linejoin: round;
}

.jp.is-live .jp__token {
  display: grid;
}

.jp.is-live .jp__end {
  height: 24vh;
}
</style>
