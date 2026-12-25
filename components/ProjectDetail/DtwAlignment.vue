<script lang="ts" setup>
import {computed, onBeforeUnmount, ref, watch} from 'vue'
import {animate, stagger, svg, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'
import {dtw, pointwiseDistance, referenceContour, warpedContour} from '~/composables/useDtw'

/**
 * The interactive core of the write-up: two pitch contours for the same
 * utterance at different speaking rates, the warping path DTW finds between
 * them, and — the actual argument of the project — what the naive
 * sample-against-sample distance does to the same pair.
 */

const SAMPLES = 48
const W = 720
const H = 320
const PAD_X = 44
const BAND = 78
const REF_MID = 96
const LEARNER_MID = 240

const rate = ref(1.25)
const base = referenceContour(SAMPLES)

const learner = computed(() => warpedContour(base, rate.value))
const result = computed(() => dtw(base, learner.value))
const naive = computed(() => pointwiseDistance(base, learner.value))
const ratio = computed(() => naive.value / Math.max(result.value.distance, 1e-6))

const x = (i: number) => PAD_X + (i / (SAMPLES - 1)) * (W - PAD_X * 2)
const scale = (v: number) => (v - 0.35) / 0.75 // contours live roughly in 0.35–1.1

const toPath = (values: number[], mid: number) =>
  values.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${(mid - (scale(v) - 0.5) * BAND).toFixed(1)}`).join(' ')

const refPath = computed(() => toPath(base, REF_MID))
const learnerPath = computed(() => toPath(learner.value, LEARNER_MID))

// every second pair, otherwise the ribbon turns into a solid block of ink
const links = computed(() =>
  result.value.path.filter((_, k) => k % 2 === 0).map(([i, j]) => ({
    x1: x(i), y1: REF_MID - (scale(base[i]) - 0.5) * BAND,
    x2: x(j), y2: LEARNER_MID - (scale(learner.value[j]) - 0.5) * BAND
  }))
)

const root = ref<HTMLElement | null>(null)
const dtwLabel = ref('0.000')
const naiveLabel = ref('0.000')
let numberAnims: ReturnType<typeof animate>[] = []

const runNumbers = () => {
  numberAnims.forEach(a => a.pause())
  numberAnims = [
    animate({v: Number(dtwLabel.value)}, {
      v: result.value.distance, duration: 500, ease: 'outQuad',
      onUpdate: (self: any) => { dtwLabel.value = utils.round(self.targets[0].v, 3).toFixed(3) }
    }),
    animate({v: Number(naiveLabel.value)}, {
      v: naive.value, duration: 500, ease: 'outQuad',
      onUpdate: (self: any) => { naiveLabel.value = utils.round(self.targets[0].v, 3).toFixed(3) }
    })
  ]
}

/** the curves are drawn by CSS until the panel is reached; hide them so the
 *  draw-on is what the reader actually sees */
const prime = () => {
  if (!root.value) return
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  utils.set(root.value.querySelectorAll('.dtw-curve'), {opacity: 0})
}

const play = () => {
  if (!root.value) return
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const curves = root.value.querySelectorAll<SVGPathElement>('.dtw-curve')
  const linkEls = root.value.querySelectorAll<SVGLineElement>('.dtw-link')

  if (reduced) {
    utils.set([...curves], {opacity: 1})
    utils.set(linkEls, {opacity: 0.35})
    return
  }

  utils.set(curves, {opacity: 1})
  animate(svg.createDrawable(curves), {draw: ['0 0', '0 1'], duration: 1100, ease: 'inOutQuad'})
  animate(linkEls, {
    opacity: [0, 0.35],
    duration: 380,
    delay: stagger(14, {start: 320}),
    ease: 'outQuad'
  })
  runNumbers()
}

usePlayInView(root, play, prime)

// re-running on every slider tick would thrash; the numbers still track live
watch(rate, () => {
  runNumbers()
  if (root.value && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    utils.set(root.value.querySelectorAll('.dtw-link'), {opacity: 0.35})
  }
})

onBeforeUnmount(() => numberAnims.forEach(a => a.pause()))
</script>

<template>
  <div ref="root" class="dtw">
    <div class="dtw__head">
      <div>
        <h3 class="dtw__title">Try it: two speakers, one utterance</h3>
        <p class="dtw__sub">
          Drag the speaking rate. The grey ribbon is the alignment DTW finds between the two pitch contours.
        </p>
      </div>
      <button class="dtw__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <svg :viewBox="`0 0 ${W} ${H}`" class="dtw__stage" role="img"
         aria-label="Two pitch contours connected by the warping path found by dynamic time warping">
      <g class="dtw__links">
        <line v-for="(l, k) in links" :key="k" :x1="l.x1" :x2="l.x2" :y1="l.y1" :y2="l.y2" class="dtw-link"/>
      </g>
      <path :d="refPath" class="dtw-curve dtw-curve--ref"/>
      <path :d="learnerPath" class="dtw-curve dtw-curve--learner"/>
      <text :y="REF_MID - BAND / 2 - 22" class="dtw__legend" x="44">Native reference · JVS_ver1</text>
      <text :y="LEARNER_MID + BAND / 2 + 30" class="dtw__legend" x="44">Learner attempt · rate ×{{ rate.toFixed(2) }}</text>
    </svg>

    <label class="dtw__control">
      <span>Speaking rate</span>
      <input v-model.number="rate" max="1.6" min="0.6" step="0.01" type="range"/>
      <output>×{{ rate.toFixed(2) }}</output>
    </label>

    <div class="dtw__scores">
      <div class="dtw__score dtw__score--good">
        <span class="dtw__score-label">With DTW</span>
        <span class="dtw__score-value">{{ dtwLabel }}</span>
      </div>
      <div class="dtw__score dtw__score--bad">
        <span class="dtw__score-label">Sample-against-sample</span>
        <span class="dtw__score-value">{{ naiveLabel }}</span>
      </div>
      <p class="dtw__verdict">
        <template v-if="ratio > 1.4">
          Same words, different pace — the naive comparison reads
          <strong>{{ ratio.toFixed(1) }}× worse</strong> than it should. DTW stretches the timeline instead of
          punishing the speaker for it.
        </template>
        <template v-else>
          At matching speeds both measures agree. Move the slider away from ×1.00 to see them diverge.
        </template>
      </p>
    </div>
  </div>
</template>

<style scoped>
.dtw {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.5rem;
  color: var(--ink);
}

.dtw__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1rem;
}

.dtw__title {
  font-size: 1.15rem;
  font-weight: 700;
  margin-bottom: 0.25rem;
}

.dtw__sub {
  font-size: 0.9rem;
  color: var(--ink-dim);
  max-width: 46ch;
  line-height: 1.5;
}

.dtw__replay {
  flex: none;
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.35rem 0.85rem;
  font-size: 0.8rem;
  color: var(--ink-muted);
  transition: background 0.2s, color 0.2s;
}

.dtw__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.dtw__stage {
  width: 100%;
  height: auto;
  display: block;
}

.dtw-link {
  stroke: var(--accent-icon);
  stroke-width: 1;
  opacity: 0;
}

.dtw-curve {
  fill: none;
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.dtw-curve--ref {
  stroke: var(--warn-icon);
}

.dtw-curve--learner {
  stroke: var(--info-solid);
}

.dtw__legend {
  fill: var(--ink-faint);
  font-size: 13px;
}

.dtw__control {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  margin: 1rem 0 1.25rem;
  font-size: 0.85rem;
  color: var(--ink-dim);
}

.dtw__control input {
  flex: 1;
  accent-color: var(--accent-solid);
}

.dtw__control output {
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  min-width: 4ch;
}

.dtw__scores {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}

.dtw__score {
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  background: var(--surface-sunken);
  border-left: 3px solid;
}

.dtw__score--good {
  border-color: var(--ok-solid);
}

.dtw__score--bad {
  border-color: var(--danger-text);
}

.dtw__score-label {
  display: block;
  font-size: 0.75rem;
  color: var(--ink-dim);
  margin-bottom: 0.15rem;
}

.dtw__score-value {
  font-size: 1.5rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.dtw__verdict {
  grid-column: 1 / -1;
  font-size: 0.88rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.dtw__verdict strong {
  color: var(--warn-text);
}

@media (max-width: 640px) {
  .dtw__scores {
    grid-template-columns: 1fr;
  }
}
</style>
