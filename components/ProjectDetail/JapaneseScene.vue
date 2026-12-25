<script lang="ts" setup>
import MotionScene from '~/components/ProjectDetail/MotionScene.vue'
import type {SceneBuild} from '~/composables/useMotionScene'
import {dtw, referenceContour} from '~/composables/useDtw'

/**
 * Two voices, one sentence, and a number saying how alike they were.
 *
 * The eleven words are the study's own split, and the score is a real row from
 * the first results table on this page (4_よう.wav). The curves are synthetic,
 * but the lines joining them are a genuine DTW path computed over them, by the
 * same function the interactive panels further down use.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'How two voices get compared',
    beats: [
      {label: 'Two people say it', text: 'The same Japanese sentence, spoken at two different speeds.'},
      {label: 'Split into words', text: 'Vosk finds where each word starts and ends, so like is compared with like. Here, the word よう.'},
      {label: 'Sound becomes curves', text: 'Praat reads the pitch and the intensity of that word from each recording.'},
      {label: 'Line up, then score', text: 'Dynamic Time Warping pairs the moments that match, however fast each person spoke, and the distance left over becomes a similarity.'}
    ],
    note: 'Curves are synthetic. The word split is from the study, and the score is one of its two results for 4_よう.wav, from the first results table below.',
    a: 'Reference', b: 'Speaker',
    pitch: 'pitch', intensity: 'intensity',
    distance: 'Distance', similarity: 'Similarity'
  },
  th: {
    title: 'เสียงสองคนถูกเทียบกันยังไง',
    beats: [
      {label: 'สองคนพูดประโยคเดียวกัน', text: 'ประโยคภาษาญี่ปุ่นประโยคเดียวกัน พูดด้วยความเร็วไม่เท่ากัน'},
      {label: 'ตัดเป็นคำ', text: 'Vosk หาว่าแต่ละคำเริ่มและจบตรงไหน จะได้เทียบคำเดียวกันกับคำเดียวกัน ในที่นี้คือคำว่า よう'},
      {label: 'เสียงกลายเป็นเส้น', text: 'Praat อ่านระดับเสียงสูงต่ำ (pitch) กับความดัง (intensity) ของคำนั้นจากแต่ละไฟล์'},
      {label: 'จับคู่ แล้วให้คะแนน', text: 'Dynamic Time Warping จับคู่จังหวะที่ตรงกัน ไม่ว่าใครพูดเร็วหรือช้า ระยะห่างที่เหลือกลายเป็นคะแนนความเหมือน'}
    ],
    note: 'เส้นกราฟเป็นข้อมูลจำลอง ส่วนการตัดคำมาจากงานวิจัยจริง และคะแนนเป็นหนึ่งในสองผลของไฟล์ 4_よう.wav จากตารางผลลัพธ์แรกด้านล่าง',
    a: 'เสียงอ้างอิง', b: 'ผู้พูด',
    pitch: 'pitch', intensity: 'intensity',
    distance: 'ระยะห่าง', similarity: 'ความเหมือน'
  }
})

const WORDS = ['また', '東寺', 'の', 'よう', 'に', '五', '大', '明王', 'と', '呼ば', 'れる']
const PICK = 3

const DISTANCE = 53.9
const SIMILARITY = 97.37

/* ---- the drawing, in a 600 x 200 box: reference above, speaker below ----- */

const W = 600
const A_BASE = 86
const B_BASE = 196
const TALL = 72

const a = referenceContour(48)
/** the same word from someone who lingers on the start of it and hurries the end */
const b = a.map((_, i) => {
  const pos = (i / (a.length - 1)) ** 1.5 * (a.length - 1)
  const lo = Math.floor(pos)
  const hi = Math.min(a.length - 1, lo + 1)
  return a[lo] + (a[hi] - a[lo]) * (pos - lo)
})
const top = Math.max(...a, ...b)

const xAt = (i: number, n: number) => 8 + (i / (n - 1)) * (W - 16)
const yAt = (v: number, base: number) => base - (v / top) * TALL

const line = (vals: number[], base: number) =>
    vals.map((v, i) => `${i ? 'L' : 'M'}${xAt(i, vals.length).toFixed(1)} ${yAt(v, base).toFixed(1)}`).join('')

/** loudness: a single swell, a little later for the slower speaker */
const swell = (base: number, peak: number) => {
  const pts = Array.from({length: 40}, (_, i) => {
    const t = i / 39
    const v = Math.sin(Math.PI * t ** (Math.log(0.5) / Math.log(peak))) * 0.62
    return `L${xAt(i, 40).toFixed(1)} ${(base - v * TALL).toFixed(1)}`
  })
  return `M8 ${base}${pts.join('')}L${W - 8} ${base}Z`
}

const curves = [
  {key: 'a', pitch: line(a, A_BASE), intensity: swell(A_BASE, 0.42)},
  {key: 'b', pitch: line(b, B_BASE), intensity: swell(B_BASE, 0.56)}
]

/** every fourth step of the real warping path, as a line between the curves */
const links = dtw(a, b).path
    .filter((_, i) => i % 4 === 0)
    .map(([i, j]) => ({
      x1: xAt(i, a.length).toFixed(1), y1: yAt(a[i], A_BASE).toFixed(1),
      x2: xAt(j, b.length).toFixed(1), y2: yAt(b[j], B_BASE).toFixed(1)
    }))

/** a waveform with a clump per word; arithmetic, not random, so SSR agrees */
const BARS = 66
const wave = (base: number, seed: number) => Array.from({length: BARS}, (_, i) => {
  const word = (i % 6) / 5
  const h = 10 + Math.sin(Math.PI * word) * 34 + Math.abs(Math.sin(i * seed)) * 22
  return {
    x: (8 + i * ((W - 16) / BARS)).toFixed(1),
    y: (base - 38 - h / 2).toFixed(1),
    h: h.toFixed(1),
    on: Math.floor(i / 6) === PICK
  }
})
const waves = [...wave(A_BASE, 2.3), ...wave(B_BASE, 3.7)]

const build: SceneBuild = ({tl, q, beat}) => {
  const bars = q('.jp2-bar')

  let t = beat(0)
  tl.from(q('.jp2-who'), {autoAlpha: 0, x: -12, stagger: 0.5}, t)
    .fromTo(bars, {scaleY: 0, autoAlpha: 1, transformOrigin: '50% 50%'}, {
      scaleY: 1, duration: 0.35, stagger: {each: 0.016}
    }, t + 0.2)

  t = beat(1)
  tl.from(q('.jp2-word'), {autoAlpha: 0, y: 14, duration: 0.35, stagger: 0.07}, t)
    .to(q('.jp2-bar:not(.is-on)'), {autoAlpha: 0.15, duration: 0.4}, t + 1.3)
    .from(q('.jp2-word:not(.is-on)'), {opacity: 1, duration: 0.4, immediateRender: false}, t + 1.3)
    .from(q('.jp2-ring'), {autoAlpha: 0, scale: 1.4, duration: 0.45, ease: 'back.out(1.8)'}, t + 1.3)

  t = beat(2)
  tl.to(bars, {scaleY: 0, autoAlpha: 0, duration: 0.45, stagger: {amount: 0.25, from: 'center'}}, t)
    .from(q('.jp2-key'), {autoAlpha: 0, duration: 0.4}, t + 0.4)
    .from(q('.jp2-curve'), {clipPath: 'inset(0% 100% 0% 0%)', duration: 1.3, stagger: 0.35, ease: 'power1.inOut'}, t + 0.45)

  t = beat(3)
  tl.from(q('.jp2-link'), {autoAlpha: 0, duration: 0.25, stagger: 0.07}, t)
    .from(q('.jp2-score'), {autoAlpha: 0, y: 14, duration: 0.45}, t + 1.2)
    .from(q('.jp2-fill'), {scaleX: 0, duration: 1, ease: 'power2.out'}, t + 1.4)
  const pct = q('.jp2-pct')[0] as HTMLElement
  const n = {v: 0}
  tl.to(n, {
    v: SIMILARITY, duration: 1, ease: 'power2.out',
    onUpdate: () => (pct.textContent = `${n.v.toFixed(2)}%`)
  }, t + 1.4)
}
</script>

<template>
  <MotionScene :beats="copy.beats" :build="build" :note="copy.note" :title="copy.title">
    <div class="jp2">
      <p class="jp2-words" lang="ja">
        <span v-for="(w, i) in WORDS" :key="w" :class="['jp2-word', i === PICK && 'is-on']">{{ w }}<i
            v-if="i === PICK" aria-hidden="true" class="jp2-ring"></i></span>
      </p>

      <div class="jp2-plot">
        <span class="jp2-who jp2-who--a">{{ copy.a }}</span>
        <span class="jp2-who jp2-who--b">{{ copy.b }}</span>
        <div aria-hidden="true" class="jp2-draw">
          <svg preserveAspectRatio="none" viewBox="0 0 600 200">
            <line v-for="(l, i) in links" :key="i" class="jp2-link" v-bind="l"/>
          </svg>
          <svg v-for="c in curves" :key="c.key" :class="['jp2-curve', `jp2-curve--${c.key}`]"
               preserveAspectRatio="none" viewBox="0 0 600 200">
            <path :d="c.intensity" class="jp2-intensity"/>
            <path :d="c.pitch" class="jp2-pitch"/>
          </svg>
          <svg preserveAspectRatio="none" viewBox="0 0 600 200">
            <rect v-for="(r, i) in waves" :key="i" :class="['jp2-bar', r.on && 'is-on']"
                  :height="r.h" :x="r.x" :y="r.y" rx="2" width="5"/>
          </svg>
        </div>
      </div>

      <div class="jp2-foot">
        <p class="jp2-key"><span class="is-pitch">{{ copy.pitch }}</span><span class="is-intensity">{{ copy.intensity }}</span></p>
        <div class="jp2-score">
          <span>{{ copy.distance }} <b>{{ DISTANCE.toFixed(2) }}</b></span>
          <span aria-hidden="true" class="jp2-meter"><i :style="{ width: SIMILARITY + '%' }" class="jp2-fill"></i></span>
          <span>{{ copy.similarity }} <b class="jp2-pct">{{ SIMILARITY }}%</b></span>
        </div>
      </div>
    </div>
  </MotionScene>
</template>

<style scoped>
.jp2 {
  display: grid;
  gap: 1rem;
}

.jp2-words {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.4rem;
  margin: 0;
}

.jp2-word {
  position: relative;
  border-radius: 0.35rem;
  padding: 0.2rem 0.55rem;
  background: var(--surface-well);
  font-size: 1rem;
  color: var(--ink-2);
  opacity: 0.55;
}

.jp2-word.is-on {
  background: var(--accent-fill);
  color: var(--accent-text-strong);
  font-weight: 600;
  opacity: 1;
}

.jp2-ring {
  position: absolute;
  inset: -3px;
  border: 2px solid var(--accent-link);
  border-radius: 0.5rem;
}

.jp2-plot {
  display: grid;
  grid-template: repeat(2, 1fr) / 6rem minmax(0, 1fr);
  height: 13rem;
}

.jp2-who {
  align-self: center;
  font-size: 0.82rem;
  font-weight: 600;
}

.jp2-who--a {
  color: var(--accent-text);
}

.jp2-who--b {
  color: var(--info-text);
}

.jp2-draw {
  position: relative;
  grid-area: 1 / 2 / 3 / 3;
}

.jp2-draw svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.jp2-draw :is(path, line) {
  vector-effect: non-scaling-stroke;
}

.jp2-pitch {
  fill: none;
  stroke-width: 2.5;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.jp2-curve--a .jp2-pitch {
  stroke: var(--accent-link);
}

.jp2-curve--b .jp2-pitch {
  stroke: var(--info-solid);
}

.jp2-curve--a .jp2-intensity {
  fill: rgb(var(--c-accent-solid) / 0.16);
}

.jp2-curve--b .jp2-intensity {
  fill: rgb(var(--c-info-solid) / 0.16);
}

.jp2-link {
  stroke: var(--ink-faint);
  stroke-width: 1.2;
}

/* the waveform is what the curves replaced, so it is not in the finished picture */
.jp2-bar {
  opacity: 0;
  fill: var(--ink-faint);
}

.jp2-foot {
  display: grid;
  grid-template-columns: 1fr minmax(0, 28rem);
  gap: 0.75rem 1.5rem;
  align-items: center;
}

.jp2-key {
  display: flex;
  gap: 1rem;
  margin: 0;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.jp2-key span {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
}

.jp2-key span::before {
  content: '';
  width: 1.1rem;
  height: 3px;
  border-radius: 999px;
  background: var(--ink-dim);
}

.jp2-key .is-intensity::before {
  height: 0.65rem;
  border-radius: 2px;
  background: rgb(var(--c-ink-dim) / 0.25);
}

.jp2-score {
  display: grid;
  grid-template-columns: auto minmax(3rem, 1fr) auto;
  gap: 0.75rem;
  align-items: center;
  font-size: 0.82rem;
  color: var(--ink-muted);
}

.jp2-score b {
  font-weight: 700;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}

/* wide enough for the finished number, so counting up does not move the meter */
.jp2-pct {
  display: inline-block;
  min-width: 3.6rem;
}

.jp2-meter {
  height: 0.5rem;
  border-radius: 999px;
  background: var(--surface-well);
  overflow: hidden;
}

.jp2-fill {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--accent-link);
  transform-origin: left center;
}

@media (max-width: 767px) {
  .jp2-word {
    padding-inline: 0.4rem;
    font-size: 0.9rem;
  }

  .jp2-plot {
    grid-template-columns: 4.25rem minmax(0, 1fr);
    height: 11rem;
  }

  .jp2-who {
    font-size: 0.76rem;
  }

  .jp2-foot {
    grid-template-columns: minmax(0, 1fr);
  }

  .jp2-score {
    grid-template-columns: 1fr auto;
  }

  .jp2-meter {
    grid-area: 2 / 1 / 3 / -1;
  }
}
</style>
