<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {animate, createTimeline, svg, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * The processing pipeline, redrawn as an SVG the browser can animate: each
 * stage lands in order, the connectors draw themselves, and a packet then
 * loops the whole route so the direction of travel is never ambiguous.
 */

type Node = {
  id: string
  x: number; y: number; w: number; h: number
  lines: string[]
  tone: 'teal' | 'crimson' | 'amber' | 'plain'
  note?: string
}

const nodes: Node[] = [
  {id: 'input', x: 12, y: 150, w: 170, h: 66, lines: ['WAV input'], note: 'JVS_ver1', tone: 'plain'},
  {id: 'acoustic', x: 232, y: 22, w: 240, h: 54, lines: ['Acoustic model'], note: 'vosk-model-ja-0.22', tone: 'teal'},
  {id: 'split', x: 232, y: 104, w: 240, h: 62, lines: ['Prediction data', 'for split words'], tone: 'crimson'},
  {id: 'transform', x: 232, y: 194, w: 240, h: 44, lines: ['Transform data'], tone: 'crimson'},
  {id: 'extract', x: 270, y: 238, w: 164, h: 84, lines: ['extract', 'pitch + intensity'], note: 'Praat', tone: 'amber'},
  {id: 'collect', x: 556, y: 258, w: 240, h: 54, lines: ['Word collection'], tone: 'crimson'},
  {id: 'dtw', x: 556, y: 152, w: 240, h: 66, lines: ['Compare voices', 'Dynamic Time Warping'], tone: 'crimson'},
  {id: 'out', x: 556, y: 40, w: 240, h: 54, lines: ['Output: similarity score'], tone: 'teal'}
]

// each edge is one path, so it can both draw itself and carry the packet
const edges = [
  'M186 183 H208 V49 H228',
  'M352 80 V100',
  'M352 170 V190',
  'M438 280 H500 V285 H552',
  'M676 258 V222',
  'M676 152 V98'
]

const root = ref<HTMLElement | null>(null)
let tl: ReturnType<typeof createTimeline> | null = null
let packetAnim: ReturnType<typeof animate> | null = null

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    boxes: el.querySelectorAll<SVGGElement>('.wf-node'),
    paths: el.querySelectorAll<SVGPathElement>('.wf-edge'),
    packet: el.querySelector<SVGCircleElement>('.wf-packet')
  }
}

/** hidden from the moment it mounts, so scrolling to it is what starts it */
const prime = () => {
  const p = parts()
  if (!p) return
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  utils.set([...p.boxes, ...p.paths, p.packet], {opacity: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  const {boxes, paths, packet} = p

  tl?.revert()
  packetAnim?.pause()

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    utils.set([...boxes, ...paths], {opacity: 1, scale: 1})
    utils.set(packet, {opacity: 0})
    return
  }

  utils.set([...boxes, ...paths, packet], {opacity: 0})

  tl = createTimeline()
  tl.add(boxes, {
    opacity: [0, 1],
    scale: [0.9, 1],
    duration: 420,
    delay: (_: unknown, i: number) => i * 180,
    ease: 'out(3)'
  }, 0)
  tl.add(paths, {opacity: 1, duration: 1}, 0)
  tl.add(svg.createDrawable(paths), {
    draw: ['0 0', '0 1'],
    duration: 320,
    delay: (_: unknown, i: number) => 260 + i * 180,
    ease: 'inOut(2)'
  }, 0)

  // one packet, walked along every connector in turn, forever
  const motions = [...paths].map(p => svg.createMotionPath(p))
  packetAnim = animate(packet, {
    keyframes: motions.flatMap((m, i) => ([
      {x: m.translateX, y: m.translateY, opacity: 1, duration: 620, ease: 'inOut(2)'},
      ...(i < motions.length - 1 ? [{opacity: 0, duration: 1, delay: 260}] : [])
    ])),
    loop: true,
    loopDelay: 500,
    delay: 1900
  })
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => {
  tl?.revert()
  packetAnim?.pause()
})
</script>

<template>
  <figure ref="root" class="wf">
    <div class="wf__bar">
      <h3 class="wf__title">Processing pipeline</h3>
      <button class="wf__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <svg class="wf__svg" role="img" viewBox="0 0 812 340"
         aria-label="Pipeline: WAV input to acoustic model, split words, transform data, pitch and intensity extraction, word collection, dynamic time warping comparison, similarity score output">
      <defs>
        <marker id="wf-arrow" markerHeight="6" markerWidth="7" orient="auto" refX="6" refY="3">
          <path class="wd-arrow" d="M0 0 L7 3 L0 6 Z"/>
        </marker>
      </defs>

      <path v-for="(d, i) in edges" :key="i" :d="d" class="wf-edge" marker-end="url(#wf-arrow)"/>

      <g v-for="n in nodes" :key="n.id" :class="['wf-node', `wf-node--${n.tone}`]">
        <rect :height="n.h" :width="n.w" :x="n.x" :y="n.y" rx="8"/>
        <text :x="n.x + n.w / 2" :y="n.y + n.h / 2 - (n.lines.length - 1) * 9 - (n.note ? 7 : 0) + 5"
              class="wf-node__label" text-anchor="middle">
          <tspan v-for="(line, li) in n.lines" :key="li" :dy="li ? 18 : 0" :x="n.x + n.w / 2">{{ line }}</tspan>
        </text>
        <text v-if="n.note" :x="n.x + n.w / 2" :y="n.y + n.h - 12" class="wf-node__note" text-anchor="middle">
          {{ n.note }}
        </text>
      </g>

      <circle class="wf-packet" r="5"/>
    </svg>

    <figcaption class="wf__caption">
      Audio never leaves the pipeline as audio — it becomes split words, then pitch and intensity curves, and only then
      does DTW compare it against the reference.
    </figcaption>
  </figure>
</template>

<style scoped>
.wf {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.wf__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.wf__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: 0;
}

.wf__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.wf__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.wf__svg {
  width: 100%;
  height: auto;
  display: block;
  overflow: visible;
}

.wf-edge {
  fill: none;
  stroke: var(--ink-faint);
  stroke-width: 2;
}

.wf-node rect {
  stroke-width: 1.5;
}

.wf-node__label {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0;
}

.wf-node__note {
  font-size: 11px;
  letter-spacing: 0;
  opacity: 0.75;
}

.wf-node--teal rect { fill: var(--chart-5); stroke: var(--chart-5); }
.wf-node--crimson rect { fill: var(--chart-4); stroke: var(--chart-4); }
.wf-node--amber rect { fill: var(--warn-solid-soft); stroke: var(--chart-8); }
.wf-node--plain rect { fill: var(--surface-sunken); stroke: var(--ink-faint); }

.wf-node--teal text, .wf-node--crimson text { fill: var(--on-solid); }
.wf-node--amber text { fill: var(--warn-text-strong); }
.wf-node--plain text { fill: var(--ink-2); }

.wf-packet {
  fill: var(--chart-7);
  opacity: 0;
}

.wf__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.wd-arrow { fill: var(--ink-faint); }
</style>
