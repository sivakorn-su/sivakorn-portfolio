<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {createTimeline, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * Two queries meet the MCP server's three gates. A read walks through all
 * three, reaches the database and brings rows back; a write is stopped at the
 * first gate and never leaves the server. Loops, so both outcomes are seen.
 */

const gates = [
  {x: 230, label: ['Keyword', 'guard']},
  {x: 390, label: ['Always', 'rolled back']},
  {x: 550, label: ['Read-only', 'result check']}
]

const root = ref<HTMLElement | null>(null)
let tl: ReturnType<typeof createTimeline> | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    gates: [...el.querySelectorAll<SVGGElement>('.rg-gate')],
    gateBoxes: [...el.querySelectorAll<SVGRectElement>('.rg-gate rect')],
    db: el.querySelector<SVGGElement>('.rg-db')!,
    read: el.querySelector<SVGGElement>('.rg-read')!,
    rows: el.querySelector<SVGGElement>('.rg-rows')!,
    write: el.querySelector<SVGGElement>('.rg-write')!,
    blocked: el.querySelector<SVGTextElement>('.rg-blocked')!
  }
}

const prime = () => {
  const p = parts()
  if (!p || reduced()) return
  utils.set([...p.gates, p.db, p.read, p.rows, p.write, p.blocked], {opacity: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  tl?.revert()

  if (reduced()) {
    utils.set([...p.gates, p.db, p.read], {opacity: 1})
    utils.set([p.rows, p.write, p.blocked], {opacity: 0})
    return
  }

  utils.set([...p.gates, p.db], {opacity: 0})
  createTimeline()
      .add(p.gates, {opacity: [0, 1], translateY: [16, 0], duration: 420, delay: (_: unknown, i: number) => i * 140, ease: 'out(3)'}, 0)
      .add(p.db, {opacity: [0, 1], translateY: [16, 0], duration: 420, ease: 'out(3)'}, 420)

  // chip right edge starts at x=170; it reaches a gate's middle when it has moved (gate.x + 50 - 170)
  const pass = (gx: number) => ((gx + 50 - 170) / 540) * 2400

  tl = createTimeline({loop: true, loopDelay: 900, delay: 900})
  tl.set([p.read, p.rows, p.write, p.blocked], {opacity: 0, translateX: 0})
  tl.set(p.gateBoxes, {fill: '#f9fafb', stroke: '#d1d5db'})

  // a read: through every gate, into the database, rows back out
  tl.add(p.read, {opacity: [0, 1], duration: 250}, 0)
  tl.add(p.read, {translateX: [0, 540], duration: 2400, ease: 'inOut(1.4)'}, 250)
  p.gateBoxes.forEach((box, i) => {
    tl!.add(box, {fill: ['#f9fafb', '#dcfce7', '#f9fafb'], stroke: ['#d1d5db', '#16a34a', '#d1d5db'], duration: 700}, 250 + pass(gates[i].x) - 200)
  })
  tl.add(p.read, {opacity: 0, duration: 250}, 2650)
  tl.add(p.rows, {opacity: [0, 1], translateX: [540, 540], duration: 200}, 2750)
  tl.add(p.rows, {translateX: [540, 0], duration: 1800, ease: 'inOut(1.4)'}, 2950)
  tl.add(p.rows, {opacity: 0, duration: 300}, 4900)

  // a write: stopped cold at the first gate
  tl.add(p.write, {opacity: [0, 1], duration: 250}, 5400)
  tl.add(p.write, {translateX: [0, 60], duration: 700, ease: 'out(2)'}, 5650)
  tl.add(p.gateBoxes[0], {fill: ['#f9fafb', '#fee2e2'], stroke: ['#d1d5db', '#dc2626'], duration: 250}, 6300)
  tl.add(p.write, {translateX: [60, 48, 60, 52, 60], duration: 450}, 6350)
  tl.add(p.blocked, {opacity: [0, 1], duration: 300}, 6400)
  tl.add(p.write, {opacity: 0, translateX: [60, 30], duration: 500}, 7300)
  tl.add(p.gateBoxes[0], {fill: '#f9fafb', stroke: '#d1d5db', duration: 400}, 7600)
  tl.add(p.blocked, {opacity: 0, duration: 400}, 7900)
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.revert())
</script>

<template>
  <figure ref="root" class="rg">
    <div class="rg__bar">
      <h3 class="rg__title">What happens to a query</h3>
      <button class="rg__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <svg class="rg__svg" role="img" viewBox="0 0 800 220"
         aria-label="A read query passes the keyword guard, the always-rolled-back transaction and the read-only result check, reaches Neo4j and returns rows. A write query is stopped at the keyword guard.">
      <line class="rg-lane" x1="20" x2="790" y1="110" y2="110"/>

      <g v-for="g in gates" :key="g.x" class="rg-gate">
        <rect :x="g.x" height="150" rx="10" width="100" y="35"/>
        <text :x="g.x + 50" class="rg-gate__label" text-anchor="middle" y="58">
          <tspan v-for="(l, i) in g.label" :key="i" :dy="i ? 15 : 0" :x="g.x + 50">{{ l }}</tspan>
        </text>
      </g>

      <g class="rg-db">
        <rect height="150" rx="10" width="90" x="700" y="35"/>
        <text class="rg-db__label" text-anchor="middle" x="745" y="104">Neo4j</text>
        <text class="rg-db__note" text-anchor="middle" x="745" y="122">Aura</text>
      </g>

      <g class="rg-read rg-chip">
        <rect height="34" rx="17" width="150" x="20" y="93"/>
        <text text-anchor="middle" x="95" y="115">MATCH … RETURN</text>
      </g>

      <g class="rg-rows rg-chip">
        <rect height="34" rx="17" width="150" x="20" y="141"/>
        <text text-anchor="middle" x="95" y="163">rows + claim ids</text>
      </g>

      <g class="rg-write rg-chip">
        <rect height="34" rx="17" width="150" x="20" y="93"/>
        <text text-anchor="middle" x="95" y="115">MERGE (n) SET …</text>
      </g>

      <text class="rg-blocked" text-anchor="middle" x="280" y="206">write rejected before it leaves the server</text>
    </svg>

    <figcaption class="rg__caption">
      Any one gate is enough to stop a write. All three exist because the caller is a model, and a model can be
      talked into trying.
    </figcaption>
  </figure>
</template>

<style scoped>
.rg {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.rg__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.rg__title {
  font-size: 1rem;
  font-weight: 700;
  color: #111827;
}

.rg__replay {
  border: 1px solid #d1d5db;
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: #4b5563;
}

.rg__replay:hover {
  background: #f3f4f6;
  color: #111827;
}

.rg__svg {
  width: 100%;
  height: auto;
  display: block;
  overflow: visible;
}

.rg-lane {
  stroke: #e5e7eb;
  stroke-width: 2;
  stroke-dasharray: 4 6;
}

.rg-gate rect {
  fill: #f9fafb;
  stroke: #d1d5db;
  stroke-width: 1.5;
}

.rg-gate__label {
  font-size: 12px;
  font-weight: 600;
  fill: #374151;
}

.rg-db rect {
  fill: #0f766e;
  stroke: #115e59;
  stroke-width: 1.5;
}

.rg-db__label {
  font-size: 15px;
  font-weight: 700;
  fill: #fff;
}

.rg-db__note {
  font-size: 11px;
  fill: #ccfbf1;
}

.rg-chip text {
  font-size: 12px;
  font-weight: 600;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.rg-read rect { fill: #7c3aed; }
.rg-read text { fill: #fff; }
.rg-rows rect { fill: #dbeafe; stroke: #2563eb; stroke-width: 1.5; }
.rg-rows text { fill: #1e3a8a; }
.rg-write rect { fill: #b3123f; }
.rg-write text { fill: #fff; }

.rg-read, .rg-rows, .rg-write, .rg-blocked {
  opacity: 0;
}

.rg-blocked {
  font-size: 12px;
  font-weight: 600;
  fill: #b91c1c;
}

.rg__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: #4b5563;
}
</style>
