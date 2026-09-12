<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * Where a request goes after retrieval has finished with it, and what the
 * self-hosted half of the pool does that a hosted endpoint cannot.
 *
 * The last four steps are the point of the panel. A retrieval prompt is mostly
 * passages; prefix caching only helps while the prompt starts identically, which
 * retrieval rarely arranges; LMCache reuses cached blocks wherever they sit and
 * keeps them outside the engine entirely.
 *
 * Sourced from the LMCache docs and repository rather than from memory:
 * CacheBlend for non-prefix reuse, a tiered store across CPU memory, local disk
 * and remote backends, and a standalone daemon so caches outlive the engine.
 */

const W = 976
const H = 310

const A = {x: 8, y: 121, w: 210, h: 88}
const B = {x: 290, y: 121, w: 210, h: 88}
const C1 = {x: 600, y: 22, w: 360, h: 76}
const C2 = {x: 600, y: 128, w: 360, h: 76}
const D = {x: 600, y: 224, w: 360, h: 76}

const midY = A.y + A.h / 2

const steps = [
  {
    title: 'Credits are checked before anything runs',
    body: 'A request arriving from the OpenWebUI front end hits FastAPI first, where the caller\'s remaining credits are checked and deducted. Doing it here rather than afterwards means a request that cannot be paid for never reaches a model at all.'
  },
  {
    title: 'One API in front of every model',
    body: 'LiteLLM presents a single OpenAI-compatible surface to everything upstream. Which model serves a request becomes a routing decision rather than a change in the code that called it.'
  },
  {
    title: 'Hosted for breadth, self-hosted for the rest',
    body: 'OpenRouter covers the long tail of hosted models without a separate integration each time. Traffic that should stay in-house goes to a self-hosted vLLM instead.'
  },
  {
    title: 'A retrieval prompt is mostly passages',
    body: 'System instructions and the passages retrieval returned are the bulk of every request. The question itself is a short tail on the end, and all of it has to be processed before the first token of an answer appears.'
  },
  {
    title: 'Prefix caching stops at the first difference',
    body: 'A prefix cache can only reuse a prompt that starts identically. Retrieval rarely obliges: ask something else and different passages come back, in a different order, so everything from the first changed token onwards is computed again, even the passages already seen.'
  },
  {
    title: 'LMCache reuses a block wherever it sits',
    body: 'CacheBlend lifts reuse past the prefix, matching cached KV blocks at any position in the prompt and recomputing only the tokens needed to keep the answer coherent. A passage processed yesterday in second place is still a cache hit today in third.'
  },
  {
    title: 'And it keeps those caches outside the engine',
    body: 'LMCache runs as its own layer with a tiered store behind it, spilling from GPU and CPU memory out to local disk and remote backends. Caches outlive the request that built them, survive the engine restarting, and are shared between serving instances. Long-context, multi-turn and retrieval workloads are exactly what it is built for.'
  }
]

const LAST = steps.length - 1

/**
 * The same prompt under three regimes. Widths are proportions of one prompt, not
 * token counts — the shape is the argument, the numbers would be invented.
 */
const promptRows = [
  {
    key: 'first',
    name: 'First question',
    note: 'nothing to reuse yet',
    segs: [
      {label: 'system prompt', w: 22, state: 'compute'},
      {label: 'passage A', w: 29, state: 'compute'},
      {label: 'passage B', w: 29, state: 'compute'},
      {label: 'question', w: 20, state: 'ask'}
    ]
  },
  {
    key: 'prefix',
    name: 'New question, prefix caching alone',
    note: 'retrieval returned C then A, so reuse ends at the system prompt',
    segs: [
      {label: 'system prompt', w: 22, state: 'gpu'},
      {label: 'passage C', w: 29, state: 'compute'},
      {label: 'passage A', w: 29, state: 'compute'},
      {label: 'question', w: 20, state: 'ask'}
    ]
  },
  {
    key: 'lmcache',
    name: 'The same question, with LMCache',
    note: 'passage A is a hit in its new position',
    segs: [
      {label: 'system prompt', w: 22, state: 'gpu'},
      {label: 'passage C', w: 29, state: 'compute'},
      {label: 'passage A', w: 29, state: 'lm'},
      {label: 'question', w: 20, state: 'ask'}
    ]
  }
]

const tiers = ['GPU and CPU memory', 'Local disk', 'Remote backends']

const root = ref<HTMLElement | null>(null)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

/** dash the full length of a path so a tween can draw it back in */
const prepareDraw = (el: SVGPathElement) => {
  const len = el.getTotalLength()
  gsap.set(el, {strokeDasharray: len, strokeDashoffset: len})
}

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)

  // same deferral as SystemFlow: ScrollSmoother does not exist during a child's
  // own onMounted, and pinType is chosen when the trigger is built
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return

    mm = gsap.matchMedia()

    mm.add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
      el.classList.add('is-scrubbed')

      const q = gsap.utils.selector(el)
      const glows = gsap.utils.toArray<SVGElement>('.mr-node__glow', el)
      const panels = gsap.utils.toArray<HTMLElement>('.mr__panel', el)
      const links = gsap.utils.toArray<SVGPathElement>('.mr__link', el)

      links.forEach(prepareDraw)
      gsap.set(panels.slice(1), {autoAlpha: 0, y: 14})
      gsap.set(glows.slice(1), {opacity: 0})
      gsap.set(q('.mr__kv'), {autoAlpha: 0, y: 14})
      gsap.set(q('.mr__kv-row'), {autoAlpha: 0})
      gsap.set(q('.mr__kv-fill'), {scaleX: 0, transformOrigin: 'left center'})
      gsap.set(q('.mr__tiers'), {autoAlpha: 0})

      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: el,
          start: 'center center',
          end: `+=${LAST * 24}%`,
          pin: true,
          pinType: 'transform',
          scrub: 0.6,
          invalidateOnRefresh: true
        }
      })

      const swap = (i: number, at: number) => {
        tl.to(panels[i - 1], {autoAlpha: 0, y: -14, duration: 0.35}, at)
          .to(panels[i], {autoAlpha: 1, y: 0, duration: 0.35}, at + 0.3)
      }

      /** a row appears, then its computed segments fill left to right */
      const drawRow = (key: string, at: number) => {
        tl.to(q(`.mr__kv-row--${key}`), {autoAlpha: 1, duration: 0.3}, at)
          .to(q(`.mr__kv-row--${key} .mr__kv-fill`), {
            scaleX: 1,
            ease: 'none',
            duration: 0.32,
            stagger: 0.16
          }, at + 0.15)
      }

      // 1 → 2: the straight run into the router
      tl.to(links[0], {strokeDashoffset: 0, ease: 'none', duration: 1}, 0)
        .to(glows[1], {opacity: 1, duration: 0.3}, 0.7)
      swap(1, 0.6)

      // 2 → 3: the fork out of it
      tl.to([links[1], links[2]], {strokeDashoffset: 0, ease: 'none', duration: 1}, 1)
        .to([glows[2], glows[3]], {opacity: 1, duration: 0.3, stagger: 0.1}, 1.6)
      swap(2, 1.6)

      // 3 → 4: attention moves to the self-hosted side, and one prompt is opened up
      tl.to(q('.mr-node--hosted'), {opacity: 0.3, duration: 0.4}, 2.4)
        .to(q('.mr__kv'), {autoAlpha: 1, y: 0, duration: 0.4}, 2.4)
      drawRow('first', 2.5)
      swap(3, 2.6)

      // 4 → 5: the same prompt again, and how little a prefix cache can save
      drawRow('prefix', 3.5)
      swap(4, 3.6)

      // 5 → 6: LMCache joins, and the moved passage is a hit after all
      tl.to(links[3], {strokeDashoffset: 0, ease: 'none', duration: 0.5}, 4.4)
        .to(glows[4], {opacity: 1, duration: 0.3}, 4.7)
      drawRow('lmcache', 4.6)
      swap(5, 4.6)

      // 6 → 7: where those caches actually live
      tl.to(q('.mr__tiers'), {autoAlpha: 1, duration: 0.3}, 5.5)
        .from(q('.mr__tier'), {y: 10, autoAlpha: 0, duration: 0.3, stagger: 0.12}, 5.6)
      swap(6, 5.6)

      setTimeout(() => ScrollTrigger.refresh(), 0)

      return () => el.classList.remove('is-scrubbed')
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
  <figure ref="root" class="mr">
    <div class="mr__rail">
      <svg
          :viewBox="`0 0 ${W} ${H}`"
          aria-label="A request passes a credit check in FastAPI, then a LiteLLM router, which sends it either to OpenRouter or to a self-hosted vLLM, whose KV cache is extended by LMCache"
          class="mr__svg"
          role="img"
      >
        <path :d="`M${A.x + A.w} ${midY} L${B.x} ${midY}`" class="mr__link"/>
        <path
            :d="`M${B.x + B.w} ${midY} C${B.x + B.w + 56} ${midY}, ${C1.x - 56} ${C1.y + C1.h / 2}, ${C1.x} ${C1.y + C1.h / 2}`"
            class="mr__link"
        />
        <path
            :d="`M${B.x + B.w} ${midY} C${B.x + B.w + 56} ${midY}, ${C2.x - 56} ${C2.y + C2.h / 2}, ${C2.x} ${C2.y + C2.h / 2}`"
            class="mr__link"
        />
        <path :d="`M${C2.x + C2.w / 2} ${C2.y + C2.h} L${D.x + D.w / 2} ${D.y}`" class="mr__link mr__link--down"/>

        <g class="mr-node">
          <rect :height="A.h" :width="A.w" :x="A.x" :y="A.y" class="mr-node__box" rx="12"/>
          <rect :height="A.h" :width="A.w" :x="A.x" :y="A.y" class="mr-node__glow" rx="12"/>
          <text :x="A.x + A.w / 2" :y="A.y + 38" class="mr-node__label" text-anchor="middle">Quota check</text>
          <text :x="A.x + A.w / 2" :y="A.y + 60" class="mr-node__sub" text-anchor="middle">FastAPI · credits</text>
        </g>

        <g class="mr-node">
          <rect :height="B.h" :width="B.w" :x="B.x" :y="B.y" class="mr-node__box" rx="12"/>
          <rect :height="B.h" :width="B.w" :x="B.x" :y="B.y" class="mr-node__glow" rx="12"/>
          <text :x="B.x + B.w / 2" :y="B.y + 38" class="mr-node__label" text-anchor="middle">LiteLLM</text>
          <text :x="B.x + B.w / 2" :y="B.y + 60" class="mr-node__sub" text-anchor="middle">one API surface</text>
        </g>

        <g class="mr-node mr-node--hosted">
          <rect :height="C1.h" :width="C1.w" :x="C1.x" :y="C1.y" class="mr-node__box" rx="12"/>
          <rect :height="C1.h" :width="C1.w" :x="C1.x" :y="C1.y" class="mr-node__glow" rx="12"/>
          <text :x="C1.x + C1.w / 2" :y="C1.y + 32" class="mr-node__label" text-anchor="middle">OpenRouter</text>
          <text :x="C1.x + C1.w / 2" :y="C1.y + 54" class="mr-node__sub" text-anchor="middle">hosted models</text>
        </g>

        <g class="mr-node mr-node--inhouse">
          <rect :height="C2.h" :width="C2.w" :x="C2.x" :y="C2.y" class="mr-node__box" rx="12"/>
          <rect :height="C2.h" :width="C2.w" :x="C2.x" :y="C2.y" class="mr-node__glow" rx="12"/>
          <text :x="C2.x + C2.w / 2" :y="C2.y + 32" class="mr-node__label" text-anchor="middle">vLLM</text>
          <text :x="C2.x + C2.w / 2" :y="C2.y + 54" class="mr-node__sub" text-anchor="middle">self-hosted</text>
        </g>

        <g class="mr-node mr-node--lmcache">
          <rect :height="D.h" :width="D.w" :x="D.x" :y="D.y" class="mr-node__box" rx="12"/>
          <rect :height="D.h" :width="D.w" :x="D.x" :y="D.y" class="mr-node__glow" rx="12"/>
          <text :x="D.x + D.w / 2" :y="D.y + 32" class="mr-node__label" text-anchor="middle">LMCache</text>
          <text :x="D.x + D.w / 2" :y="D.y + 54" class="mr-node__sub" text-anchor="middle">non-prefix KV reuse · tiered store
          </text>
        </g>
      </svg>
    </div>

    <div class="mr__panels">
      <p v-for="step in steps" :key="step.title" class="mr__panel">
        <strong class="mr__panel-title">{{ step.title }}</strong>
        <span>{{ step.body }}</span>
      </p>
    </div>

    <div class="mr__kv">
      <div class="mr__kv-head">
        <p class="mr__kv-lead">What vLLM has to compute, per request</p>
        <p class="mr__legend">
          <span class="mr__legend-item"><i class="mr__sw mr__sw--compute"></i>computed now</span>
          <span class="mr__legend-item"><i class="mr__sw mr__sw--gpu"></i>prefix cache hit</span>
          <span class="mr__legend-item"><i class="mr__sw mr__sw--lm"></i>LMCache hit</span>
        </p>
      </div>

      <div v-for="row in promptRows" :key="row.key" :class="['mr__kv-row', `mr__kv-row--${row.key}`]">
        <span class="mr__kv-name">
          {{ row.name }}
          <em class="mr__kv-note">{{ row.note }}</em>
        </span>
        <span class="mr__kv-bar">
          <span
              v-for="seg in row.segs"
              :key="seg.label"
              :class="['mr__kv-seg', `is-${seg.state}`]"
              :style="{ flex: `0 0 ${seg.w}%` }"
          >
            <span v-if="seg.state === 'compute' || seg.state === 'ask'" class="mr__kv-fill"></span>
            <em>{{ seg.label }}</em>
          </span>
        </span>
      </div>

      <div class="mr__tiers">
        <p class="mr__kv-lead">Where LMCache keeps them</p>
        <div class="mr__tier-list">
          <span v-for="tier in tiers" :key="tier" class="mr__tier">{{ tier }}</span>
        </div>
      </div>
    </div>

    <figcaption class="mr__note">
      Bar lengths are illustrative. LMCache's own comparison demo, two vLLM instances sharing a cached document
      through a local SSD, reports its engine running almost six times faster than stock vLLM on that workload —
      their measurement on their hardware, not a figure from this platform.
    </figcaption>
  </figure>
</template>

<style scoped>
.mr {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.mr__svg {
  width: 100%;
  height: auto;
  display: block;
}

.mr__link {
  fill: none;
  stroke: #c4b5fd;
  stroke-width: 2.5;
  stroke-linecap: round;
}

.mr__link--down {
  stroke: #67e8f9;
}

.mr-node__box {
  fill: #fff;
  stroke: #e5e7eb;
  stroke-width: 1.5;
}

.mr-node__glow {
  fill: #f5f3ff;
  stroke: #7c3aed;
  stroke-width: 1.8;
}

.mr-node--lmcache .mr-node__glow {
  fill: #ecfeff;
  stroke: #0891b2;
}

.mr-node__label {
  fill: #111827;
  font-size: 18px;
  font-weight: 600;
}

.mr-node__sub {
  fill: #6b7280;
  font-size: 13px;
}

.mr__panels {
  position: relative;
  margin-top: 1.1rem;
}

.mr.is-scrubbed .mr__panels {
  min-height: 8.5rem;
}

.mr__panel {
  display: block;
  font-size: 0.9rem;
  line-height: 1.65;
  color: #4b5563;
}

.mr__panel + .mr__panel {
  margin-top: 0.85rem;
}

.mr.is-scrubbed .mr__panel {
  position: absolute;
  inset: 0;
}

.mr.is-scrubbed .mr__panel + .mr__panel {
  margin-top: 0;
}

.mr__panel-title {
  display: block;
  color: #111827;
  font-weight: 600;
  margin-bottom: 0.2rem;
}

/* one prompt drawn to proportion, three times over */
.mr__kv {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: 1px solid #f3f4f6;
}

.mr__kv-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}

.mr__kv-lead {
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #9ca3af;
  margin: 0 0 0.7rem;
}

.mr__legend {
  display: flex;
  gap: 0.9rem;
  flex-wrap: wrap;
  margin: 0 0 0.7rem;
  font-size: 0.74rem;
  color: #6b7280;
}

.mr__legend-item {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}

.mr__sw {
  width: 0.85rem;
  height: 0.85rem;
  border-radius: 0.2rem;
  display: inline-block;
}

.mr__sw--compute {
  background: #ddd6fe;
}

.mr__sw--gpu {
  background: repeating-linear-gradient(-45deg, #f5f3ff, #f5f3ff 4px, #ede9fe 4px, #ede9fe 8px);
  border: 1px dashed #c4b5fd;
}

.mr__sw--lm {
  background: repeating-linear-gradient(-45deg, #ecfeff, #ecfeff 4px, #cffafe 4px, #cffafe 8px);
  border: 1px dashed #67e8f9;
}

.mr__kv-row {
  display: grid;
  grid-template-columns: 15rem 1fr;
  align-items: center;
  gap: 1rem;
}

.mr__kv-row + .mr__kv-row {
  margin-top: 0.7rem;
}

.mr__kv-name {
  font-size: 0.82rem;
  color: #374151;
}

.mr__kv-note {
  display: block;
  font-style: normal;
  font-size: 0.74rem;
  color: #9ca3af;
  line-height: 1.4;
  margin-top: 0.1rem;
}

.mr__kv-bar {
  display: flex;
  gap: 4px;
  height: 2.2rem;
}

.mr__kv-seg {
  position: relative;
  border-radius: 0.35rem;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f9fafb;
}

.mr__kv-fill {
  position: absolute;
  inset: 0;
  background: #ddd6fe;
}

.mr__kv-seg.is-ask .mr__kv-fill {
  background: #fde68a;
}

/* hatched rather than filled: nothing was computed for this stretch */
.mr__kv-seg.is-gpu {
  background: repeating-linear-gradient(-45deg, #f5f3ff, #f5f3ff 6px, #ede9fe 6px, #ede9fe 12px);
  border: 1px dashed #c4b5fd;
}

.mr__kv-seg.is-lm {
  background: repeating-linear-gradient(-45deg, #ecfeff, #ecfeff 6px, #cffafe 6px, #cffafe 12px);
  border: 1px dashed #67e8f9;
}

.mr__kv-seg em {
  position: relative;
  font-style: normal;
  font-size: 0.72rem;
  color: #4b5563;
  padding: 0 0.4rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mr__kv-seg.is-gpu em {
  color: #6d28d9;
  font-weight: 600;
}

.mr__kv-seg.is-lm em {
  color: #0e7490;
  font-weight: 600;
}

.mr__tiers {
  margin-top: 1.1rem;
}

.mr__tier-list {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.mr__tier {
  border: 1px dashed #67e8f9;
  background: #ecfeff;
  color: #0e7490;
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  font-weight: 500;
}

.mr__note {
  margin-top: 1rem;
  font-size: 0.8rem;
  line-height: 1.6;
  color: #9ca3af;
}

@media (max-width: 767px) {
  .mr {
    padding: 1rem;
  }

  .mr__rail {
    overflow-x: auto;
  }

  .mr__svg {
    min-width: 640px;
  }

  .mr__kv-row {
    grid-template-columns: 1fr;
    gap: 0.35rem;
  }

  .mr__kv-seg em {
    font-size: 0.66rem;
    padding: 0 0.2rem;
  }
}
</style>
