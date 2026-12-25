<script lang="ts" setup>
import {nextTick, onBeforeUnmount, ref, watch} from 'vue'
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

const colorMode = useColorMode()

// anime.js cannot tween `var(--…)`, and reads rgb() only with commas
const token = (name: string) => themeColor(name).replace(/(\d) (?=\d)/g, '$1, ')
const colours = () => ({
  box: token('surface-sunken'),
  line: token('border-strong'),
  passBox: colorMode.value === 'dark' ? '#12382c' : '#dcfce7',
  pass: '#16a34a',
  stopBox: token('danger-fill'),
  stop: token('danger-text')
})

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

  const c = colours()

  // chip right edge starts at x=170; it reaches a gate's middle when it has moved (gate.x + 50 - 170)
  const pass = (gx: number) => ((gx + 50 - 170) / 540) * 2400

  tl = createTimeline({loop: true, loopDelay: 900, delay: 900})
  tl.set([p.read, p.rows, p.write, p.blocked], {opacity: 0, translateX: 0})
  tl.set(p.gateBoxes, {fill: c.box, stroke: c.line})

  // a read: through every gate, into the database, rows back out
  tl.add(p.read, {opacity: [0, 1], duration: 250}, 0)
  tl.add(p.read, {translateX: [0, 540], duration: 2400, ease: 'inOut(1.4)'}, 250)
  p.gateBoxes.forEach((box, i) => {
    tl!.add(box, {fill: [c.box, c.passBox, c.box], stroke: [c.line, c.pass, c.line], duration: 700}, 250 + pass(gates[i].x) - 200)
  })
  tl.add(p.read, {opacity: 0, duration: 250}, 2650)
  tl.add(p.rows, {opacity: [0, 1], translateX: [540, 540], duration: 200}, 2750)
  tl.add(p.rows, {translateX: [540, 0], duration: 1800, ease: 'inOut(1.4)'}, 2950)
  tl.add(p.rows, {opacity: 0, duration: 300}, 4900)

  // a write: stopped cold at the first gate
  tl.add(p.write, {opacity: [0, 1], duration: 250}, 5400)
  tl.add(p.write, {translateX: [0, 60], duration: 700, ease: 'out(2)'}, 5650)
  tl.add(p.gateBoxes[0], {fill: [c.box, c.stopBox], stroke: [c.line, c.stop], duration: 250}, 6300)
  tl.add(p.write, {translateX: [60, 48, 60, 52, 60], duration: 450}, 6350)
  tl.add(p.blocked, {opacity: [0, 1], duration: 300}, 6400)
  tl.add(p.write, {opacity: 0, translateX: [60, 30], duration: 500}, 7300)
  tl.add(p.gateBoxes[0], {fill: c.box, stroke: c.line, duration: 400}, 7600)
  tl.add(p.blocked, {opacity: 0, duration: 400}, 7900)
}

usePlayInView(root, play, prime)

// the tweened colours are resolved values, so a theme change has to rebuild
watch(() => colorMode.value, () => nextTick(() => { if (tl) play() }))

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
  background: var(--surface);
  border: 1px solid var(--border);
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
  color: var(--ink);
}

.rg__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.rg__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.rg__svg {
  width: 100%;
  height: auto;
  display: block;
  overflow: visible;
}

.rg-lane {
  stroke: var(--border);
  stroke-width: 2;
  stroke-dasharray: 4 6;
}

.rg-gate rect {
  fill: var(--surface-sunken);
  stroke: var(--border-strong);
  stroke-width: 1.5;
}

.rg-gate__label {
  font-size: 12px;
  font-weight: 600;
  fill: var(--ink-2);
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
  fill: var(--danger-text);
}

.rg__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}
</style>
