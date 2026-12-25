<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'
import {animate, createTimeline, svg, utils} from 'animejs'
import CountUp from '~/components/ProjectDetail/CountUp.vue'

/**
 * The opening card for a project page, with a living picture beside the text
 * instead of a flat box: a knowledge graph that keeps wiring itself, or a road
 * seen through a dashcam that a detector keeps scanning. The picture drifts
 * against the scroll for depth, and the figures underneath count up.
 */

type Stat = { value: number; label: string; prefix?: string; suffix?: string; decimals?: number }

const props = defineProps<{
  /** technology names; leave out where the page introduces them later */
  kicker?: string[]
  title: string
  variant: 'graph' | 'road'
  stats?: Stat[]
}>()

const root = ref<HTMLElement | null>(null)
const art = ref<HTMLElement | null>(null)
const running: { pause: () => void }[] = []
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

// a fixed, hand-placed network so the server and the browser draw the same thing
const gNodes = [
  [70, 70], [170, 40], [260, 95], [120, 160], [215, 190], [320, 60], [345, 165],
  [60, 250], [165, 270], [275, 285], [380, 250], [420, 110], [455, 200], [235, 140]
]
const gEdges = [
  [0, 1], [1, 2], [0, 3], [3, 4], [2, 13], [13, 4], [2, 5], [5, 11], [6, 12], [11, 12],
  [13, 6], [4, 9], [3, 7], [7, 8], [8, 9], [9, 10], [10, 12], [6, 10], [1, 13], [8, 4]
]
const pulseEdges = [[0, 3, 4, 9, 10, 12], [1, 2, 5, 11, 12], [7, 8, 4, 13, 6, 10]]
const pulsePath = (chain: number[]) =>
    chain.map((n, i) => `${i ? 'L' : 'M'}${gNodes[n][0]} ${gNodes[n][1]}`).join(' ')

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const playGraph = (el: HTMLElement) => {
  const nodes = el.querySelectorAll<SVGCircleElement>('.ph-g-node')
  const edges = el.querySelectorAll<SVGLineElement>('.ph-g-edge')
  const routes = [...el.querySelectorAll<SVGPathElement>('.ph-g-route')]
  const pulses = [...el.querySelectorAll<SVGCircleElement>('.ph-g-pulse')]

  utils.set(nodes, {opacity: 0, scale: 0.2})
  const tl = createTimeline()
  tl.add(nodes, {opacity: 1, scale: 1, duration: 520, delay: (_: unknown, i: number) => i * 70, ease: 'outBack(2)'}, 200)
  tl.add(svg.createDrawable(edges), {draw: ['0 0', '0 1'], duration: 600, delay: (_: unknown, i: number) => i * 55, ease: 'inOut(2)'}, 500)
  running.push(tl)

  // nodes keep breathing, each on its own clock
  nodes.forEach((n, i) => {
    running.push(animate(n, {
      translateX: [0, ((i % 3) - 1) * 4], translateY: [0, ((i * 7) % 5) - 2],
      duration: 2200 + (i % 5) * 300, delay: 1800, ease: 'inOut(2)', loop: true, alternate: true
    }))
  })

  // signals travel the network along three routes, staggered
  routes.forEach((r, i) => {
    const m = svg.createMotionPath(r)
    running.push(animate(pulses[i], {
      x: m.translateX, y: m.translateY,
      opacity: [0, 1, 1, 0],
      duration: 3200, delay: 2200 + i * 1100, ease: 'inOut(1.5)', loop: true, loopDelay: 900
    }))
  })
}

const playRoad = (el: HTMLElement) => {
  const lanes = el.querySelectorAll<SVGLineElement>('.ph-r-lane')
  const scan = el.querySelector<SVGRectElement>('.ph-r-scan')!
  const boxes = [...el.querySelectorAll<SVGGElement>('.ph-r-box')]
  const rec = el.querySelector<SVGCircleElement>('.ph-r-rec')!
  const cars = el.querySelectorAll<SVGGElement>('.ph-r-car')

  running.push(animate(lanes, {strokeDashoffset: [0, -44], duration: 480, ease: 'linear', loop: true}))
  running.push(animate(scan, {translateY: [0, 210], opacity: [0, 0.8, 0.8, 0], duration: 2400, ease: 'inOut(1.2)', loop: true, loopDelay: 400}))
  running.push(animate(rec, {opacity: [1, 0.15], duration: 600, loop: true, alternate: true}))
  cars.forEach((car, i) => {
    running.push(animate(car, {
      translateY: [0, i === 1 ? 6 : -5],
      scale: [1, i === 1 ? 1.04 : 0.97],
      duration: 2600 + i * 500,
      ease: 'inOut(2)', loop: true, alternate: true
    }))
  })

  // a detection lands on each road user in turn, then lets go
  utils.set(boxes, {opacity: 0, scale: 1.25})
  const tl = createTimeline({loop: true, loopDelay: 600})
  boxes.forEach((b, i) => {
    tl.add(b, {opacity: [0, 1], scale: [1.25, 1], duration: 380, ease: 'out(3)'}, 300 + i * 650)
  })
  tl.add(boxes, {opacity: 0, duration: 400}, 300 + boxes.length * 650 + 1600)
  running.push(tl)
}

onMounted(() => {
  const el = root.value
  if (!el || reduced()) return

  if (props.variant === 'graph') playGraph(el)
  else playRoad(el)

  // depth: the picture drifts slower than the page; deferred a tick so the
  // trigger measures the layout ScrollSmoother has already transformed
  gsap.registerPlugin(ScrollTrigger)
  timer = setTimeout(() => {
    mm = gsap.matchMedia()
    mm.add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
      gsap.to(art.value, {
        yPercent: 18,
        rotate: props.variant === 'graph' ? 4 : 0,
        ease: 'none',
        scrollTrigger: {trigger: el, start: 'top top', end: 'bottom top', scrub: true}
      })
    })
  }, 0)
})

onBeforeUnmount(() => {
  running.splice(0).forEach(a => a.pause())
  if (timer) clearTimeout(timer)
  mm?.revert()
})
</script>

<template>
  <section ref="root" class="ph">
    <div class="ph__grid">
      <div class="ph__text">
        <p v-if="kicker?.length" v-reveal:stagger="{ each: 0.06, y: 12, clear: true }" class="ph__kicker">
          <span v-for="k in kicker" :key="k" class="ph__chip">{{ k }}</span>
        </p>
        <h1 v-reveal:words="{ each: 0.06 }" class="ph__title">{{ title }}</h1>
        <div v-reveal="{ y: 22, delay: 0.25 }" class="ph__lead">
          <slot/>
        </div>
      </div>

      <div ref="art" class="ph__art" aria-hidden="true">
        <svg v-if="variant === 'graph'" class="ph__svg" viewBox="0 0 500 320">
          <defs>
            <radialGradient id="ph-glow">
              <stop offset="0%" stop-color="#a78bfa" stop-opacity="0.45"/>
              <stop offset="100%" stop-color="#a78bfa" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle cx="250" cy="160" fill="url(#ph-glow)" r="190"/>
          <line v-for="(e, i) in gEdges" :key="'e' + i" :x1="gNodes[e[0]][0]" :x2="gNodes[e[1]][0]"
                :y1="gNodes[e[0]][1]" :y2="gNodes[e[1]][1]" class="ph-g-edge"/>
          <path v-for="(c, i) in pulseEdges" :key="'r' + i" :d="pulsePath(c)" class="ph-g-route"/>
          <circle v-for="(n, i) in gNodes" :key="'n' + i" :class="['ph-g-node', `ph-g-node--${i % 3}`]"
                  :cx="n[0]" :cy="n[1]" :r="i === 13 || i === 4 ? 13 : 9"/>
          <circle v-for="i in pulseEdges.length" :key="'p' + i" class="ph-g-pulse" r="5"/>
        </svg>

        <svg v-else class="ph__svg" viewBox="0 0 500 320">
          <defs>
            <clipPath id="ph-r-clip">
              <rect height="300" rx="16" width="480" x="10" y="10"/>
            </clipPath>
          </defs>
          <g clip-path="url(#ph-r-clip)">
            <rect class="ph-r-sky" height="300" width="480" x="10" y="10"/>
            <polygon class="ph-r-road" points="215,120 285,120 490,310 10,310"/>
            <line class="ph-r-lane" x1="238" x2="150" y1="120" y2="310"/>
            <line class="ph-r-lane" x1="262" x2="350" y1="120" y2="310"/>

            <g class="ph-r-car">
              <rect fill="#f59e0b" height="44" rx="8" width="20" x="126" y="226"/>
            </g>
            <g class="ph-r-car">
              <rect fill="#60a5fa" height="28" rx="6" width="48" x="226" y="150"/>
            </g>
            <g class="ph-r-car">
              <rect fill="#e5e7eb" height="54" rx="9" width="92" x="300" y="208"/>
              <rect fill="#6b7280" height="14" rx="3" width="68" x="312" y="216"/>
            </g>

            <g class="ph-r-box">
              <rect class="ph-r-box__r" height="62" width="40" x="116" y="216"/>
              <text class="ph-r-box__t" x="116" y="211">#4 bike</text>
            </g>
            <g class="ph-r-box">
              <rect class="ph-r-box__r" height="40" width="62" x="219" y="144"/>
              <text class="ph-r-box__t" x="219" y="139">#7 car</text>
            </g>
            <g class="ph-r-box">
              <rect class="ph-r-box__r ph-r-box__r--flag" height="70" width="108" x="292" y="200"/>
              <text class="ph-r-box__t ph-r-box__t--flag" x="292" y="195">#12 no plate</text>
            </g>

            <rect class="ph-r-scan" height="3" width="480" x="10" y="80"/>
          </g>
          <circle class="ph-r-rec" cx="36" cy="34" r="6"/>
          <text class="ph-r-hud" x="48" y="39">REC</text>
          <text class="ph-r-hud" text-anchor="end" x="474" y="39">YOLO11 · ByteTrack</text>
        </svg>
      </div>
    </div>

    <div v-if="stats?.length" v-reveal:stagger="{ each: 0.1, y: 20, clear: true }" class="ph__stats">
      <div v-for="s in stats" :key="s.label" class="ph__stat">
        <div class="ph__stat-value">{{ s.prefix }}<CountUp :decimals="s.decimals" :suffix="s.suffix" :value="s.value"/></div>
        <div class="ph__stat-label">{{ s.label }}</div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.ph {
  background: var(--surface);
  border: 1px solid var(--border-soft);
  border-radius: 1rem;
  padding: 1.5rem;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  overflow: hidden;
}

@media (min-width: 768px) {
  .ph { padding: 2rem 2rem 1.75rem; }
}

.ph__grid {
  display: grid;
  gap: 1.5rem;
  align-items: center;
}

@media (min-width: 900px) {
  .ph__grid { grid-template-columns: 1.15fr 1fr; }
}

.ph__kicker {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin-bottom: 1rem;
}

.ph__chip {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--accent-text);
  background: var(--accent-fill-soft);
  border: 1px solid var(--accent-fill);
  border-radius: 999px;
  padding: 0.2rem 0.65rem;
  transition: background 0.2s, transform 0.2s;
}

.ph__chip:hover {
  background: var(--accent-fill);
  transform: translateY(-2px);
}

.ph__title {
  font-size: 1.9rem;
  line-height: 1.15;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 1.25rem;
}

@media (min-width: 768px) {
  .ph__title { font-size: 2.4rem; }
}

.ph__art {
  will-change: transform;
}

.ph__svg {
  width: 100%;
  height: auto;
  display: block;
}

.ph-g-edge { stroke: #c4b5fd; stroke-width: 1.6; }
.ph-g-route { fill: none; stroke: none; }
.ph-g-node { transform-box: fill-box; transform-origin: center; stroke: var(--surface); stroke-width: 2; }
.ph-g-node--0 { fill: #7c3aed; }
.ph-g-node--1 { fill: #0f766e; }
.ph-g-node--2 { fill: #f5b731; }
.ph-g-pulse { fill: #2563eb; stroke: var(--surface); stroke-width: 2; opacity: 0; }

.ph-r-sky { fill: #111827; }
.ph-r-road { fill: #374151; }
.ph-r-lane { stroke: #f9fafb; stroke-width: 3; stroke-dasharray: 18 26; }
.ph-r-car { transform-box: fill-box; transform-origin: center bottom; }
.ph-r-box { transform-box: fill-box; transform-origin: center; }
.ph-r-box__r { fill: none; stroke: #22c55e; stroke-width: 2.5; }
.ph-r-box__r--flag { stroke: #ef4444; }
.ph-r-box__t { font-size: 10px; font-weight: 700; fill: #4ade80; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.ph-r-box__t--flag { fill: #f87171; }
.ph-r-scan { fill: #a78bfa; opacity: 0; }
.ph-r-rec { fill: #ef4444; }
.ph-r-hud { font-size: 11px; fill: #e5e7eb; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }

.ph__stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
  margin-top: 1.75rem;
}

@media (min-width: 768px) {
  .ph__stats { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}

.ph__stat {
  background: var(--accent-fill-soft);
  border-radius: 0.75rem;
  padding: 0.9rem 1rem;
  transition: transform 0.25s, box-shadow 0.25s;
}

.ph__stat:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 24px -12px rgba(124, 58, 237, 0.45);
}

.ph__stat-value {
  font-size: 1.75rem;
  font-weight: 800;
  color: var(--accent-text);
  line-height: 1.1;
}

.ph__stat-label {
  font-size: 0.8rem;
  color: var(--ink-muted);
  margin-top: 0.2rem;
}
</style>
