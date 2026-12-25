<script lang="ts" setup>
import {computed, onBeforeUnmount, ref} from 'vue'
import {createTimeline, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * How a recording becomes the two curves DTW actually compares.
 *
 * Modelled on the study's figures for "mata" from a male speaker: two mora,
 * roughly half a second, intensity in the 30–80 dB range and F0 around
 * 100–170 Hz with a hole between the mora where nothing is voiced.
 *
 * The intensity track is genuinely derived here — windowed RMS of the sample
 * buffer, converted to dB — so the middle panel is a real transform of the
 * left one rather than a second drawing.
 */

const W = 700
const PANEL_H = 120
const SAMPLES = 900
const FRAMES = 56          // the study's intensity track had 56 frames
const WINDOW = 48          // samples per RMS window
const DURATION = 0.5       // seconds, matching the figures

// two mora, with a near-silent gap between them
const mora = [{from: 0.055, to: 0.42}, {from: 0.50, to: 0.88}]

const envelopeAt = (t: number) => {
  const m = mora.find(x => t >= x.from && t <= x.to)
  if (!m) return 0.012
  const local = (t - m.from) / (m.to - m.from)
  return Math.sin(local * Math.PI) ** 0.7
}

const rng = (seed: number) => {
  let s = seed
  return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296
}
const rand = rng(20220914)

// ±0.4 amplitude, same as the figure's y-axis
const wave = Array.from({length: SAMPLES}, (_, i) => {
  const t = i / (SAMPLES - 1)
  const carrier = Math.sin(t * 620) * 0.7 + Math.sin(t * 231) * 0.3
  return envelopeAt(t) * 0.4 * (carrier + (rand() - 0.5) * 0.35)
})

/** windowed RMS → dB, the same shape Praat reports */
const intensity = Array.from({length: FRAMES}, (_, f) => {
  const centre = Math.round((f / (FRAMES - 1)) * (SAMPLES - 1))
  let sum = 0
  let n = 0
  for (let k = -WINDOW; k <= WINDOW; k++) {
    const idx = centre + k
    if (idx < 0 || idx >= SAMPLES) continue
    sum += wave[idx] ** 2
    n++
  }
  const rms = Math.sqrt(sum / Math.max(n, 1))
  // dB relative to a floor, offset into the range the study plotted
  return Math.max(28, 20 * Math.log10(Math.max(rms, 1e-4)) + 96)
})

/** F0 per frame; 0 marks an unvoiced frame, exactly as the study's table did */
const pitch = Array.from({length: 48}, (_, f) => {
  const t = f / 47
  const m = mora.find(x => t >= x.from - 0.01 && t <= x.to + 0.01)
  if (!m) return 0
  const local = (t - m.from) / (m.to - m.from)
  return 104 + Math.sin(local * Math.PI) * 58 + (m === mora[1] ? 8 : 0)
})

const px = (i: number, n: number) => (i / (n - 1)) * W

const wavePath = wave
  .map((v, i) => `${i ? 'L' : 'M'}${px(i, SAMPLES).toFixed(1)} ${(PANEL_H / 2 - (v / 0.4) * (PANEL_H / 2 - 6)).toFixed(1)}`)
  .join(' ')

const dbY = (db: number) => PANEL_H - ((db - 25) / 60) * (PANEL_H - 10) - 5
const intensityPath = intensity
  .map((v, i) => `${i ? 'L' : 'M'}${px(i, FRAMES).toFixed(1)} ${dbY(v).toFixed(1)}`)
  .join(' ')

const hzY = (hz: number) => PANEL_H - (hz / 240) * (PANEL_H - 10) - 5
// voiced runs only: an unvoiced frame breaks the line rather than dropping it to zero
const pitchSegments = computed(() => {
  const segs: string[] = []
  let cur: string[] = []
  pitch.forEach((v, i) => {
    if (v <= 0) {
      if (cur.length > 1) segs.push(cur.join(' '))
      cur = []
      return
    }
    cur.push(`${cur.length ? 'L' : 'M'}${px(i, pitch.length).toFixed(1)} ${hzY(v).toFixed(1)}`)
  })
  if (cur.length > 1) segs.push(cur.join(' '))
  return segs
})

const unvoicedFrames = pitch.filter(v => v <= 0).length

const root = ref<HTMLElement | null>(null)
const stage = ref(0)
const stages = ['Waveform', 'Intensity (dB)', 'Pitch (Hz)']
let tl: ReturnType<typeof createTimeline> | null = null

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    waveEl: el.querySelector('.ip-wave'),
    windows: el.querySelectorAll('.ip-window'),
    intEl: el.querySelector('.ip-intensity'),
    pitchEls: el.querySelectorAll('.ip-pitch'),
    gapEls: el.querySelectorAll('.ip-gap')
  }
}

/** hidden from mount: this panel sits well below the fold */
const prime = () => {
  const p = parts()
  if (!p) return
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  utils.set([p.waveEl, p.intEl, ...p.pitchEls, ...p.gapEls, ...p.windows], {opacity: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  const {waveEl, windows, intEl, pitchEls, gapEls} = p
  tl?.revert()

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    utils.set([waveEl, intEl, ...pitchEls, ...gapEls], {opacity: 1, strokeDashoffset: 0})
    utils.set(windows, {opacity: 0})
    stage.value = 2
    return
  }

  stage.value = 0
  utils.set(waveEl, {opacity: 0})
  utils.set(windows, {opacity: 0, scaleY: 0.2})
  utils.set(intEl, {opacity: 0})
  utils.set(pitchEls, {opacity: 0})
  utils.set(gapEls, {opacity: 0})

  tl = createTimeline()

  tl.add(waveEl, {opacity: [0, 1], duration: 650, ease: 'out(2)'}, 0)

  // the RMS windows sweep the waveform, then hand off to the curve they produce
  tl.add(windows, {
    opacity: [0, 0.45, 0],
    scaleY: [0.2, 1, 1],
    duration: 620,
    delay: (_: unknown, i: number) => i * 26,
    ease: 'inOut(2)',
    onBegin: () => { stage.value = 1 }
  }, 700)

  tl.add(intEl, {opacity: [0, 1], duration: 700, ease: 'out(2)'}, 1150)

  tl.add(pitchEls, {
    opacity: [0, 1],
    duration: 520,
    delay: (_: unknown, i: number) => i * 220,
    ease: 'out(2)',
    onBegin: () => { stage.value = 2 }
  }, 2050)

  tl.add(gapEls, {opacity: [0, 1], duration: 400, ease: 'out(2)'}, 2600)
}

usePlayInView(root, play, prime)
onBeforeUnmount(() => tl?.revert())
</script>

<template>
  <figure ref="root" class="ip">
    <div class="ip__bar">
      <div class="ip__stages">
        <span v-for="(s, i) in stages" :key="s" :class="['ip__stage', i <= stage && 'is-on']">
          {{ i + 1 }}. {{ s }}
        </span>
      </div>
      <button class="ip__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <div class="ip__panels">
      <!-- 1 · waveform -->
      <div class="ip__panel">
        <p class="ip__label">amplitude</p>
        <svg :viewBox="`0 0 ${W} ${PANEL_H}`" aria-hidden="true" class="ip__svg">
          <line :x2="W" class="ip-axis" x1="0" y1="60" y2="60"/>
          <!-- the RMS windows the intensity track is measured over -->
          <rect v-for="f in FRAMES" :key="f" :x="px(f - 1, FRAMES) - 4" class="ip-window"
                height="120" rx="2" width="8" y="0"
                style="transform-box: fill-box; transform-origin: center"/>
          <path :d="wavePath" class="ip-wave"/>
          <text class="ip__tick" x="2" y="14">+0.4</text>
          <text class="ip__tick" x="2" y="116">−0.4</text>
        </svg>
      </div>

      <!-- 2 · intensity -->
      <div class="ip__panel">
        <p class="ip__label">intensity [dB] · {{ FRAMES }} frames</p>
        <svg :viewBox="`0 0 ${W} ${PANEL_H}`" aria-hidden="true" class="ip__svg">
          <line v-for="db in [40, 60, 80]" :key="db" :x2="W" :y1="dbY(db)" :y2="dbY(db)" class="ip-grid" x1="0"/>
          <text v-for="db in [40, 60, 80]" :key="`t${db}`" :y="dbY(db) - 3" class="ip__tick" x="2">{{ db }}</text>
          <path :d="intensityPath" class="ip-intensity"/>
        </svg>
      </div>

      <!-- 3 · pitch -->
      <div class="ip__panel">
        <p class="ip__label">fundamental frequency [Hz] · {{ pitch.length }} frames</p>
        <svg :viewBox="`0 0 ${W} ${PANEL_H}`" aria-hidden="true" class="ip__svg">
          <line v-for="hz in [100, 200]" :key="hz" :x2="W" :y1="hzY(hz)" :y2="hzY(hz)" class="ip-grid" x1="0"/>
          <text v-for="hz in [100, 200]" :key="`t${hz}`" :y="hzY(hz) - 3" class="ip__tick" x="2">{{ hz }}</text>
          <path v-for="(d, i) in pitchSegments" :key="i" :d="d" class="ip-pitch"/>
          <g class="ip-gap">
            <rect :width="W * 0.09" :x="W * 0.435" class="ip-gap__box" height="120" rx="3" y="0"/>
            <text :x="W * 0.48" class="ip-gap__text" text-anchor="middle" y="24">unvoiced</text>
          </g>
        </svg>
      </div>
    </div>

    <figcaption class="ip__caption">
      Intensity is the waveform's own energy — windowed RMS converted to dB, which is why its shape tracks the two
      mora exactly. Pitch is a separate track and it has holes: <strong>{{ unvoicedFrames }} of {{ pitch.length }}
      frames are unvoiced</strong> and come back as 0 Hz, so the gap has to be handled before the curves reach DTW.
      <span class="ip__note">
        Signal synthesised to the study's figures for "mata" (male speaker, 0.5 s); the RMS-to-dB conversion runs for
        real on it, the absolute values are not measurements.
      </span>
    </figcaption>
  </figure>
</template>

<style scoped>
.ip {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.ip__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 1rem;
}

.ip__stages {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
}

.ip__stage {
  color: var(--ink-faint);
  transition: color 0.3s;
}

.ip__stage.is-on {
  color: var(--ink);
  font-weight: 600;
}

.ip__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.ip__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.ip__panels {
  display: grid;
  gap: 1.1rem;
}

.ip__label {
  font-size: 0.72rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--ink-faint);
  margin-bottom: 0.25rem;
}

.ip__svg {
  width: 100%;
  height: auto;
  display: block;
  background: var(--surface-sunken);
  border-radius: 0.375rem;
}

.ip-axis {
  stroke: var(--border);
  stroke-width: 1;
}

.ip-grid {
  stroke: var(--surface-well);
  stroke-width: 1;
}

.ip__tick {
  fill: var(--ink-faint);
  font-size: 9px;
}

.ip-wave {
  fill: none;
  stroke: var(--chart-7);
  stroke-width: 0.9;
}

.ip-window {
  fill: var(--warn-solid);
  opacity: 0;
}

.ip-intensity {
  fill: none;
  stroke: var(--chart-4);
  stroke-width: 2.2;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.ip-pitch {
  fill: none;
  stroke: var(--chart-5);
  stroke-width: 2.2;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.ip-gap__box {
  fill: var(--warn-fill);
  stroke: var(--warn-dim);
  stroke-dasharray: 3 3;
}

.ip-gap__text {
  fill: var(--warn-text-strong);
  font-size: 10px;
  letter-spacing: 0.04em;
}

.ip__caption {
  margin-top: 1rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.ip__caption strong {
  color: var(--ink);
}

.ip__note {
  display: block;
  margin-top: 0.35rem;
  color: var(--ink-faint);
  font-size: 0.8rem;
}
</style>
