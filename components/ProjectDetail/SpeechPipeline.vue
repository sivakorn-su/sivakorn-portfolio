<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {createTimeline, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

const colorMode = useColorMode()

/**
 * What one recording turns into on its way through the pipeline: the raw
 * waveform, the spectrogram Praat draws from it, and the word boundaries the
 * acoustic model predicts. Stage-by-stage rather than one flat screenshot.
 *
 * The signal is synthesised so the panel works without shipping audio; the
 * shapes match what the tooling produces, the numbers are not measurements.
 */

const W = 760
const WAVE_H = 90
const SPEC_H = 110
const TIER_H = 46
const SAMPLES = 220
const BINS = 22
const COLS = 88

const words = [
  {label: 'a', from: 0.02, to: 0.17},
  {label: 'ri', from: 0.19, to: 0.36},
  {label: 'ga', from: 0.38, to: 0.57},
  {label: 'to', from: 0.59, to: 0.78},
  {label: 'u', from: 0.80, to: 0.97}
]

/** deterministic noise, so every visitor sees the same "recording" */
const rng = (seed: number) => {
  let s = seed
  return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296
}

const envelopeAt = (t: number) => {
  const w = words.find(x => t >= x.from && t <= x.to)
  if (!w) return 0.06
  const local = (t - w.from) / (w.to - w.from)
  return 0.25 + Math.sin(local * Math.PI) * 0.75
}

const rand = rng(20221207)
const wave = Array.from({length: SAMPLES}, (_, i) => {
  const t = i / (SAMPLES - 1)
  const carrier = Math.sin(t * 130) * 0.6 + Math.sin(t * 47) * 0.4
  return envelopeAt(t) * (carrier * 0.7 + (rand() - 0.5) * 0.5)
})

const wavePath = wave
  .map((v, i) => `${i ? 'L' : 'M'}${((i / (SAMPLES - 1)) * W).toFixed(1)} ${(WAVE_H / 2 - v * (WAVE_H / 2 - 4)).toFixed(1)}`)
  .join(' ')

// energy per (time, frequency) cell — louder and lower during a vowel
// grouped by column: one animation target per column instead of per cell, which
// keeps the reveal at ~90 targets rather than a couple of thousand
const rand2 = rng(99173)
const columns = Array.from({length: COLS}, (_, c) => {
  const t = c / (COLS - 1)
  const energy = envelopeAt(t)
  return {
    x: (c / COLS) * W,
    w: W / COLS + 0.6,
    bins: Array.from({length: BINS}, (_, b) => {
      const f = b / (BINS - 1)
      const formant = Math.exp(-((f - 0.14) ** 2) / 0.012) + 0.55 * Math.exp(-((f - 0.38) ** 2) / 0.02)
      return {
        y: SPEC_H - ((b + 1) / BINS) * SPEC_H,
        h: SPEC_H / BINS + 0.6,
        v: Math.min(1, energy * formant * (0.75 + rand2() * 0.4))
      }
    })
  }
})

// quiet surface → indigo → amber. The cold end is the page's own surface rather
// than a fixed white, so the spectrogram reads on either theme
const INDIGO: [number, number, number] = [165, 155, 235]
const AMBER: [number, number, number] = [245, 150, 25]

const heat = (v: number) => {
  // read so a theme change re-renders the cells; the ramp is measured, not reactive
  void colorMode.value
  const neutral = rampNeutral()
  return v < 0.45
      ? mixFromNeutral(INDIGO, v / 0.45, neutral)
      : mixFromNeutral(AMBER, (v - 0.45) / 0.55, INDIGO)
}

const root = ref<HTMLElement | null>(null)
const stage = ref(0)
const stageNames = ['Raw waveform', 'Spectrogram', 'Predicted word boundaries']
let tl: ReturnType<typeof createTimeline> | null = null

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    waveEl: el.querySelector<SVGPathElement>('.sp-wave'),
    specEls: el.querySelectorAll<SVGGElement>('.sp-col'),
    tierEls: el.querySelectorAll<SVGGElement>('.sp-word')
  }
}

/** hidden from mount, so the reveal belongs to the scroll rather than to load */
const prime = () => {
  const p = parts()
  if (!p) return
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  utils.set([p.waveEl, ...p.specEls], {opacity: 0})
  utils.set(p.tierEls, {opacity: 0, scaleX: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  const {waveEl, specEls, tierEls} = p
  tl?.revert()

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    utils.set([waveEl, ...specEls], {opacity: 1})
    utils.set(tierEls, {opacity: 1, scaleX: 1})
    stage.value = 2
    return
  }

  stage.value = 0
  utils.set([waveEl, ...specEls], {opacity: 0})
  utils.set(tierEls, {opacity: 0, scaleX: 0})

  tl = createTimeline()

  tl.add(waveEl, {opacity: [0, 1], duration: 700, ease: 'out(2)'}, 0)

  // spectrogram fills in column by column, the way an analyser produces it
  tl.add(specEls, {
    opacity: [0, 1],
    duration: 260,
    delay: (_: unknown, i: number) => i * 11,
    ease: 'out(2)',
    onBegin: () => { stage.value = 1 }
  }, 700)

  tl.add(tierEls, {
    opacity: [0, 1],
    scaleX: [0, 1],
    duration: 420,
    delay: (_: unknown, i: number) => i * 150,
    ease: 'out(3)',
    onBegin: () => { stage.value = 2 }
  }, 1850)
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.revert())
</script>

<template>
  <figure ref="root" class="sp">
    <div class="sp__bar">
      <div class="sp__stages">
        <span v-for="(name, i) in stageNames" :key="name" :class="['sp__stage', i <= stage && 'is-on']">
          {{ i + 1 }}. {{ name }}
        </span>
      </div>
      <button class="sp__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <svg :viewBox="`0 0 ${W} ${WAVE_H + SPEC_H + TIER_H + 24}`" class="sp__svg" role="img"
         aria-label="One recording shown as a waveform, then a spectrogram, then predicted word boundaries">
      <g>
        <text class="sp__axis" x="0" y="10">waveform</text>
        <path :d="wavePath" class="sp-wave" transform="translate(0, 14)"/>
      </g>

      <g :transform="`translate(0, ${WAVE_H + 20})`">
        <text class="sp__axis" x="0" y="-4">spectrogram</text>
        <rect :height="SPEC_H" :width="W" class="sp-specbg" y="0"/>
        <g v-for="(col, ci) in columns" :key="ci" class="sp-col">
          <rect v-for="(b, bi) in col.bins" :key="bi" :fill="heat(b.v)" :height="b.h" :width="col.w" :x="col.x"
                :y="b.y"/>
        </g>
      </g>

      <g :transform="`translate(0, ${WAVE_H + SPEC_H + 34})`">
        <g v-for="(w, i) in words" :key="w.label" class="sp-word" style="transform-box: fill-box; transform-origin: left center">
          <rect :width="(w.to - w.from) * W" :x="w.from * W" class="sp-word__box" height="24" rx="4" y="0"/>
          <text :x="(w.from + (w.to - w.from) / 2) * W" class="sp-word__label" text-anchor="middle" y="17">
            {{ w.label }}
          </text>
        </g>
      </g>
    </svg>

    <figcaption class="sp__caption">
      Praat renders the first two panes from the recording; the acoustic model produces the third. Splitting into words
      first is what lets DTW compare like with like instead of two whole utterances.
      <span class="sp__note">Synthesised signal — shapes are representative, values are not measurements.</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.sp {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.sp__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.9rem;
  flex-wrap: wrap;
}

.sp__stages {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
}

.sp__stage {
  color: var(--ink-faint);
  transition: color 0.3s;
}

.sp__stage.is-on {
  color: var(--ink);
  font-weight: 600;
}

.sp__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.sp__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.sp__svg {
  width: 100%;
  height: auto;
  display: block;
}

.sp__axis {
  fill: var(--ink-faint);
  font-size: 11px;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.sp-wave {
  fill: none;
  stroke: var(--info-solid);
  stroke-width: 1.2;
  stroke-linejoin: round;
}

.sp-word__box {
  fill: var(--accent-dim);
  stroke: var(--accent-icon);
  stroke-width: 1;
}

.sp-word__label {
  fill: var(--accent-text-strong);
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0;
}

.sp__caption {
  margin-top: 0.9rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.sp__note {
  display: block;
  margin-top: 0.35rem;
  color: var(--ink-faint);
  font-size: 0.8rem;
}

.sp-specbg { fill: var(--surface-sunken); }
</style>
