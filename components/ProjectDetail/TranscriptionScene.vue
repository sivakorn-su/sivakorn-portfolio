<script lang="ts" setup>
import MotionScene from '~/components/ProjectDetail/MotionScene.vue'
import type {SceneBuild} from '~/composables/useMotionScene'

/**
 * One recording turning into two attributed lines, in a single picture.
 *
 * The two lines and their times are the invented ones the transcript panel
 * further down also uses, and the waveform is laid out on their real timescale:
 * A runs 4.2 to 9.8 seconds, B runs 9.1 to 11.6, and the overlap is the 0.7
 * seconds between. The separation step therefore looks as small as it is.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'From one recording to lines with names',
    beats: [
      {label: 'One recording', text: 'It arrives as a single waveform, with nothing in it saying who is talking.'},
      {label: 'Who spoke, and when', text: 'pyannote marks each speaker’s turn, and separately marks where two people talk at once.'},
      {label: 'Pull the overlap apart', text: 'ConvTasNet splits that stretch into two streams, and WeSpeaker matches each one back to a voice.'},
      {label: 'Every line has an owner', text: 'faster-whisper writes the words. Thai spelling is tidied last, so the timestamps never move.'}
    ],
    note: 'The two lines are made up. The steps are the ones the service runs.',
    a: 'Speaker A', b: 'Speaker B', both: 'both at once', overlap: 'from overlap'
  },
  th: {
    title: 'จากไฟล์เสียงเดียวสู่บรรทัดที่มีชื่อคน',
    beats: [
      {label: 'ไฟล์เสียงหนึ่งไฟล์', text: 'เข้ามาเป็นคลื่นเส้นเดียว ไม่มีอะไรบอกว่าใครกำลังพูด'},
      {label: 'ใครพูด พูดตอนไหน', text: 'pyannote ขีดช่วงที่แต่ละคนพูด แล้วขีดแยกอีกชั้นว่าตรงไหนมีสองคนพูดพร้อมกัน'},
      {label: 'แยกช่วงที่ซ้อนออก', text: 'ConvTasNet แยกช่วงนั้นเป็นสองสาย แล้ว WeSpeaker จับแต่ละสายกลับไปหาเจ้าของเสียง'},
      {label: 'ทุกบรรทัดมีเจ้าของ', text: 'faster-whisper ถอดเป็นคำ การแก้คำสะกดภาษาไทยทำท้ายสุด timestamp จึงไม่ขยับ'}
    ],
    note: 'สองบรรทัดนี้แต่งขึ้น แต่ขั้นตอนคือขั้นตอนที่ระบบรันจริง',
    a: 'ผู้พูด A', b: 'ผู้พูด B', both: 'พูดพร้อมกัน', overlap: 'มาจากเสียงซ้อน'
  }
})

/* 74 bars over 4.2s to 11.6s, so a bar is exactly a tenth of a second */
const BARS = 74
const B_IN = 49
const A_OUT = 56
const STEP = 600 / BARS
const MID = 80

const bars = Array.from({length: BARS}, (_, i) => {
  const syllable = Math.abs(Math.sin(i * 0.62)) * 0.65 + Math.abs(Math.sin(i * 1.93)) * 0.35
  const h = 12 + syllable * 74
  const who = i < B_IN ? 'a' : i < A_OUT ? 'mix' : 'b'
  return {i, x: +(i * STEP + 1.6).toFixed(1), h: +h.toFixed(1), who}
})
const rect = (b: typeof bars[number], mid = MID, k = 1) => ({
  x: b.x, y: +(mid - (b.h * k) / 2).toFixed(1), height: +(b.h * k).toFixed(1), width: 4.9, rx: 2
})

const solo = bars.filter(b => b.who !== 'mix')
const mixed = bars.filter(b => b.who === 'mix')
const pct = (n: number) => `${((n / BARS) * 100).toFixed(2)}%`

const build: SceneBuild = ({tl, q, beat}) => {
  const raw = q('.tv-raw')

  let t = beat(0)
  tl.fromTo(raw, {scaleY: 0, autoAlpha: 1, transformOrigin: '50% 50%'}, {scaleY: 1, duration: 0.35, stagger: 0.018}, t)
    .to(raw, {scaleY: 0.55, duration: 0.3, yoyo: true, repeat: 1, stagger: {amount: 0.6}, ease: 'sine.inOut'}, t + 1.8)

  t = beat(1)
  const sweep = 1.8
  const at = (el: Element) => t + (Number((el as SVGElement).dataset.i) / BARS) * sweep
  tl.fromTo(q('.tv-wave'), {'--s': 0, '--so': 1}, {'--s': 1, duration: sweep, ease: 'none', immediateRender: false}, t)
    .to(q('.tv-wave'), {'--so': 0, duration: 0.2}, t + sweep)
    .to(raw, {autoAlpha: 0, duration: 0.1, stagger: sweep / BARS}, t)
  // each bar takes its colour as the line crosses it
  q('.tv-solo').forEach((el: Element) => tl.from(el, {autoAlpha: 0, duration: 0.1}, at(el)))
  q('.tv-mix').forEach((el: Element) => tl.fromTo(el, {autoAlpha: 0}, {autoAlpha: 1, duration: 0.1}, at(el)))
  tl.from(q('.tv-turn--a'), {scaleX: 0, duration: sweep * (A_OUT / BARS), ease: 'none'}, t)
    .from(q('.tv-turn--b'), {scaleX: 0, duration: sweep * (1 - B_IN / BARS), ease: 'none'}, t + sweep * (B_IN / BARS))
    .from(q('.tv-who'), {autoAlpha: 0, duration: 0.3, stagger: 0.9}, t + 0.1)
    .from(q('.tv-both'), {autoAlpha: 0, y: 6, duration: 0.3}, t + sweep)

  t = beat(2)
  tl.to(q('.tv-mix'), {keyframes: {scaleY: [1, 1.25, 1]}, transformOrigin: '50% 50%', duration: 0.5, ease: 'none'}, t)
    .to(q('.tv-mix'), {autoAlpha: 0, duration: 0.3}, t + 0.6)
    .from(q('.tv-up'), {y: 42, autoAlpha: 0, duration: 0.9, ease: 'power3.inOut'}, t + 0.6)
    .from(q('.tv-down'), {y: -42, autoAlpha: 0, duration: 0.9, ease: 'power3.inOut'}, t + 0.6)

  t = beat(3)
  // the rows are there from the start, empty; this is them being filled in
  tl.from(q('.tv-line b'), {scale: 0, duration: 0.4, stagger: 0.7, ease: 'back.out(2)'}, t)
    .from(q('.tv-line time'), {autoAlpha: 0, duration: 0.3, stagger: 0.7}, t + 0.15)
    .from(q('.tv-text'), {clipPath: 'inset(-20% 100% -20% 0%)', duration: 0.9, stagger: 0.7, ease: 'power1.inOut'}, t + 0.3)
    .from(q('.tv-flag'), {autoAlpha: 0, scale: 0.7, duration: 0.35, ease: 'back.out(2)'}, t + 1.8)
}
</script>

<template>
  <MotionScene :beats="copy.beats" :build="build" :note="copy.note" :title="copy.title">
    <div class="tv">
      <div aria-hidden="true" class="tv-wave">
        <svg preserveAspectRatio="none" viewBox="0 0 600 160">
          <rect v-for="b in bars" :key="`r${b.i}`" class="tv-raw" v-bind="rect(b)"/>
          <rect v-for="b in solo" :key="`s${b.i}`" :class="['tv-solo', `is-${b.who}`]" :data-i="b.i" v-bind="rect(b)"/>
          <rect v-for="b in mixed" :key="`m${b.i}`" :data-i="b.i" class="tv-mix" v-bind="rect(b)"/>
          <g class="tv-up"><rect v-for="b in mixed" :key="`u${b.i}`" class="is-a" v-bind="rect(b, 38, 0.6)"/></g>
          <g class="tv-down"><rect v-for="b in mixed" :key="`d${b.i}`" class="is-b" v-bind="rect(b, 122, 0.6)"/></g>
        </svg>
      </div>

      <div class="tv-turns">
        <p class="tv-lane">
          <span class="tv-who">{{ copy.a }}</span>
          <i :style="{ left: 0, width: pct(A_OUT) }" class="tv-turn tv-turn--a"></i>
        </p>
        <p class="tv-lane">
          <span class="tv-who">{{ copy.b }}</span>
          <i :style="{ left: pct(B_IN), width: pct(BARS - B_IN) }" class="tv-turn tv-turn--b"></i>
        </p>
        <span :style="{ left: pct(B_IN), width: pct(A_OUT - B_IN) }" class="tv-both"><em>{{ copy.both }}</em></span>
      </div>

      <div class="tv-lines">
        <p class="tv-line">
          <b class="is-a">A</b>
          <time>00:04.2 → 00:09.8</time>
          <span class="tv-text" lang="th">เรื่องงบประมาณไตรมาสหน้า ผมขอสรุปสั้น ๆ ก่อน</span>
        </p>
        <p class="tv-line">
          <b class="is-b">B</b>
          <time>00:09.1 → 00:11.6</time>
          <span class="tv-text" lang="th">ขอโทษครับ ขอแทรกนิดนึง</span>
          <small class="tv-flag">{{ copy.overlap }}</small>
        </p>
      </div>
    </div>
  </MotionScene>
</template>

<style scoped>
.tv {
  display: grid;
  gap: 0.75rem;
}

.tv-wave {
  --s: 0;
  --so: 0;
  position: relative;
}

.tv-wave svg {
  display: block;
  width: 100%;
  height: 9rem;
}

/* the scan line */
.tv-wave::after {
  content: '';
  position: absolute;
  inset-block: 0;
  left: calc(var(--s) * 100%);
  width: 2px;
  background: var(--ink-2);
  opacity: var(--so);
}

/* what the recording looked like before anything was known about it, and the
   overlap before it was separated: neither is in the finished picture */
.tv-raw,
.tv-mix {
  opacity: 0;
}

.tv-raw {
  fill: var(--ink-faint);
}

.tv-mix {
  fill: var(--warn-solid);
}

svg .is-a {
  fill: var(--accent-link);
}

svg .is-b {
  fill: var(--info-solid);
}

.tv-turns {
  position: relative;
  display: grid;
  gap: 0.35rem;
  padding-bottom: 1.4rem;
}

.tv-lane {
  position: relative;
  height: 1.6rem;
  margin: 0;
  border-radius: 0.35rem;
  background: var(--surface-well);
}

.tv-turn {
  position: absolute;
  inset-block: 0;
  border-radius: inherit;
  transform-origin: left center;
}

.tv-turn--a {
  background: var(--accent-link);
}

.tv-turn--b {
  background: var(--info-solid);
}

.tv-who {
  position: absolute;
  inset: 0 auto 0 0.6rem;
  z-index: 1;
  display: grid;
  place-items: center;
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--ink-inverse);
}

.tv-lane + .tv-lane .tv-who {
  color: var(--ink-2);
}

.tv-both {
  position: absolute;
  inset-block: -0.3rem 1.1rem;
  border: 2px dashed var(--warn-solid);
  border-radius: 0.4rem;
}

.tv-both em {
  position: absolute;
  top: calc(100% + 0.2rem);
  left: 50%;
  transform: translateX(-50%);
  font-size: 0.74rem;
  font-style: normal;
  font-weight: 600;
  color: var(--warn-text);
  white-space: nowrap;
}

.tv-lines {
  display: grid;
  gap: 0.5rem;
}

.tv-line {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.25rem 0.75rem;
  margin: 0;
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  padding: 0.5rem 0.75rem;
  background: var(--surface);
  font-size: 0.9rem;
  color: var(--ink);
}

.tv-line b {
  display: grid;
  place-items: center;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 999px;
  font-size: 0.78rem;
}

.tv-line b.is-a {
  background: var(--accent-fill);
  color: var(--accent-text-strong);
}

.tv-line b.is-b {
  background: var(--info-fill);
  color: var(--info-text);
}

.tv-line time {
  font-size: 0.78rem;
  color: var(--ink-dim);
  font-variant-numeric: tabular-nums;
}

.tv-flag {
  border-radius: 0.3rem;
  padding: 0.1rem 0.45rem;
  background: var(--warn-fill);
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--warn-text-strong);
}

@media (max-width: 767px) {
  .tv-wave svg {
    height: 7rem;
  }

  .tv-text {
    flex-basis: 100%;
  }
}
</style>
