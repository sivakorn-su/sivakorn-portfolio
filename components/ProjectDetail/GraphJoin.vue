<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {createTimeline, svg, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * The two graphs as one picture: the creator side on the left, the chip supply
 * chain on the right, and the Company node they share in the middle. Nodes
 * land, edges draw, then one query walks from a post across the join to the
 * chokepoint behind it — the hop a plain document search cannot make.
 */

type GNode = { id: string; x: number; y: number; r: number; label: string; tone: 'creator' | 'join' | 'chain' }

const nodes: GNode[] = [
  {id: 'creator', x: 80, y: 78, r: 22, label: 'Creator', tone: 'creator'},
  {id: 'post', x: 80, y: 196, r: 22, label: 'Post', tone: 'creator'},
  {id: 'trade', x: 80, y: 314, r: 22, label: 'Trade', tone: 'creator'},
  {id: 'claim', x: 236, y: 196, r: 22, label: 'Claim', tone: 'creator'},
  {id: 'company', x: 400, y: 196, r: 30, label: 'Company', tone: 'join'},
  {id: 'supplier', x: 580, y: 96, r: 22, label: 'Supplier', tone: 'chain'},
  {id: 'layer', x: 580, y: 300, r: 22, label: 'Layer', tone: 'chain'},
  {id: 'chokepoint', x: 728, y: 196, r: 24, label: 'Chokepoint', tone: 'chain'}
]

const edges = [
  {d: 'M80 102 V172', label: 'AUTHORED', lx: 88, ly: 140},
  {d: 'M80 290 V220', label: 'EVIDENCED_BY', lx: 88, ly: 258},
  {d: 'M104 196 H212', label: 'ASSERTS', lx: 158, ly: 186},
  {d: 'M260 196 H368', label: 'ABOUT', lx: 314, ly: 186},
  {d: 'M560 108 L428 182', label: 'SUPPLIES', lx: 500, ly: 130},
  {d: 'M428 210 L560 290', label: 'OPERATES_IN', lx: 500, ly: 270},
  {d: 'M600 108 L708 182', label: 'CONTROLS', lx: 664, ly: 130}
]

// the query's own route, in travel order (the supplies hop runs backwards)
const route = [
  'M104 196 H212',
  'M260 196 H368',
  'M428 182 L560 108',
  'M600 108 L708 182'
]

const root = ref<HTMLElement | null>(null)
let tl: ReturnType<typeof createTimeline> | null = null
let packetAnim: ReturnType<typeof createTimeline> | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    zones: el.querySelectorAll<SVGElement>('.gj-zone'),
    nodes: el.querySelectorAll<SVGGElement>('.gj-node'),
    edges: el.querySelectorAll<SVGPathElement>('.gj-edge'),
    labels: el.querySelectorAll<SVGTextElement>('.gj-edge-label'),
    route: el.querySelectorAll<SVGPathElement>('.gj-route'),
    packet: el.querySelector<SVGCircleElement>('.gj-packet'),
    hits: el.querySelectorAll<SVGCircleElement>('.gj-hit')
  }
}

const prime = () => {
  const p = parts()
  if (!p || reduced()) return
  utils.set([...p.zones, ...p.nodes, ...p.edges, ...p.labels, p.packet], {opacity: 0})
}

const play = () => {
  const p = parts()
  if (!p) return

  tl?.revert()
  packetAnim?.revert()

  if (reduced()) {
    utils.set([...p.zones, ...p.nodes, ...p.edges, ...p.labels], {opacity: 1})
    utils.set(p.packet, {opacity: 0})
    return
  }

  utils.set([...p.zones, ...p.nodes, ...p.edges, ...p.labels, p.packet], {opacity: 0})
  utils.set(p.hits, {opacity: 0, scale: 1})

  tl = createTimeline()
  tl.add(p.zones, {opacity: [0, 1], duration: 500, delay: (_: unknown, i: number) => i * 150, ease: 'out(2)'}, 0)
  tl.add(p.nodes, {
    opacity: [0, 1],
    scale: [0.4, 1],
    duration: 480,
    delay: (_: unknown, i: number) => 200 + i * 120,
    ease: 'outBack(1.6)'
  }, 0)
  tl.add(p.edges, {opacity: 1, duration: 1}, 600)
  tl.add(svg.createDrawable(p.edges), {
    draw: ['0 0', '0 1'],
    duration: 420,
    delay: (_: unknown, i: number) => i * 130,
    ease: 'inOut(2)'
  }, 600)
  tl.add(p.labels, {opacity: [0, 1], duration: 300, delay: (_: unknown, i: number) => i * 130}, 900)

  // one query, hopping post → claim → company → supplier → chokepoint, forever;
  // each node it reaches pulses so the path reads as a sequence of matches
  const motions = [...p.route].map(r => svg.createMotionPath(r))
  const hits = [...p.hits]
  packetAnim = createTimeline({loop: true, loopDelay: 700, delay: 2200})
  let at = 0
  motions.forEach((m, i) => {
    packetAnim!.add(p.packet!, {x: m.translateX, y: m.translateY, opacity: 1, duration: 700, ease: 'inOut(2)'}, at)
    packetAnim!.add(hits[i], {opacity: [0, 0.55, 0], scale: [1, 1.9], duration: 900, ease: 'out(2)'}, at + 650)
    at += 920
  })
  packetAnim.add(p.packet!, {opacity: 0, duration: 300}, at + 200)
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => {
  tl?.revert()
  packetAnim?.pause()
})
</script>

<template>
  <figure ref="root" class="gj">
    <div class="gj__bar">
      <h3 class="gj__title">Two graphs, one join</h3>
      <button class="gj__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <svg class="gj__svg" role="img" viewBox="0 0 800 360"
         aria-label="Creator graph on the left: creator authored post, post asserts claim, trade evidenced by post, claim about company. Supply-chain graph on the right: supplier supplies company, company operates in layer, supplier controls chokepoint. A query travels from post to chokepoint across the shared company node.">
      <defs>
        <marker id="gj-arrow" markerHeight="6" markerWidth="7" orient="auto" refX="6" refY="3">
          <path d="M0 0 L7 3 L0 6 Z" fill="#9ca3af"/>
        </marker>
      </defs>

      <g class="gj-zone">
        <rect class="gj-zone__box gj-zone__box--creator" height="330" rx="14" width="310" x="14" y="16"/>
        <text class="gj-zone__label" x="30" y="40">Creator graph</text>
      </g>
      <g class="gj-zone">
        <rect class="gj-zone__box gj-zone__box--chain" height="330" rx="14" width="330" x="456" y="16"/>
        <text class="gj-zone__label" text-anchor="end" x="770" y="40">Chip supply-chain graph</text>
      </g>

      <path v-for="(e, i) in edges" :key="'e' + i" :d="e.d" class="gj-edge" marker-end="url(#gj-arrow)"/>
      <text v-for="(e, i) in edges" :key="'l' + i" :x="e.lx" :y="e.ly" class="gj-edge-label"
            :text-anchor="i < 2 ? 'start' : 'middle'">{{ e.label }}</text>

      <path v-for="(d, i) in route" :key="'r' + i" :d="d" class="gj-route"/>

      <circle v-for="id in ['claim', 'company', 'supplier', 'chokepoint']" :key="'h' + id"
              :cx="nodes.find(n => n.id === id)!.x" :cy="nodes.find(n => n.id === id)!.y"
              :r="nodes.find(n => n.id === id)!.r" class="gj-hit"/>

      <g v-for="n in nodes" :key="n.id" :class="['gj-node', `gj-node--${n.tone}`]">
        <circle :cx="n.x" :cy="n.y" :r="n.r"/>
        <text :x="n.x" :y="n.y + n.r + 17" class="gj-node__label" text-anchor="middle">{{ n.label }}</text>
      </g>

      <circle class="gj-packet" r="6"/>
    </svg>

    <figcaption class="gj__caption">
      Companies keep the same id in both graphs, so one query can start at what a creator said and end at the
      chokepoint the claim depends on.
    </figcaption>
  </figure>
</template>

<style scoped>
.gj {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.gj__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.gj__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ink);
}

.gj__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.gj__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.gj__svg {
  width: 100%;
  height: auto;
  display: block;
  overflow: visible;
}

.gj-zone__box {
  stroke-width: 1.5;
  stroke-dasharray: 6 5;
}

.gj-zone__box--creator { fill: var(--accent-fill-soft); stroke: var(--accent-dim); }
.gj-zone__box--chain {
  fill: color-mix(in srgb, var(--chart-5) 8%, var(--surface));
  stroke: color-mix(in srgb, var(--chart-5) 45%, var(--surface));
}

.gj-zone__label {
  font-size: 12px;
  font-weight: 700;
  fill: var(--ink-dim);
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.gj-edge {
  fill: none;
  stroke: var(--ink-faint);
  stroke-width: 2;
}

.gj-edge-label {
  font-size: 10px;
  font-weight: 600;
  fill: var(--ink-dim);
  letter-spacing: 0.03em;
}

.gj-route {
  fill: none;
  stroke: none;
}

.gj-node {
  transform-box: fill-box;
  transform-origin: center;
}

.gj-node circle { stroke-width: 2; }
.gj-node--creator circle { fill: #7c3aed; stroke: #6d28d9; }
.gj-node--chain circle { fill: #0f766e; stroke: #115e59; }
.gj-node--join circle { fill: #f5b731; stroke: #d97706; }

.gj-node__label {
  font-size: 13px;
  font-weight: 600;
  fill: var(--ink-2);
}

.gj-hit {
  fill: #f59e0b;
  opacity: 0;
  transform-box: fill-box;
  transform-origin: center;
  pointer-events: none;
}

.gj-packet {
  fill: #2563eb;
  stroke: var(--surface);
  stroke-width: 2;
  opacity: 0;
}

.gj__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}
</style>
