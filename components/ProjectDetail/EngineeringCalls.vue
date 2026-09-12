<script lang="ts" setup>
import {onBeforeUnmount, reactive, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * The judgement calls, for someone who has never assembled a system like this.
 *
 * This project trained nothing — every model in it was already finished and
 * published by someone else. So there is no training loop here and no promotion
 * gate, and inventing one would describe a decision that never happened. What
 * there is instead is a run of choices about what to do with what a model hands
 * back, and in each of these four the obvious instinct is wrong.
 *
 * Every claim is read off the Space's own source: `utils.py` for the confidence
 * formula, the correction prompt and the tagging thresholds, `models.py` and
 * `config.py` for the rest.
 */

/** _confidence_metrics in utils.py, with its own weights */
const CONF = [
  {
    k: 'snr',
    w: 0.5,
    name: 'Is the level steady?',
    detail: 'Average loudness against how much it wavers. A steady signal scores near one.'
  },
  {
    k: 'zcr',
    w: 0.2,
    name: 'Does it sound like speech?',
    detail: 'How often the waveform crosses zero. Inside the range voices sit in, full marks; outside it, half.'
  },
  {
    k: 'dur',
    w: 0.3,
    name: 'Is there enough of it?',
    detail: 'Anything up to five seconds scores in proportion. A very short clip cannot score well.'
  }
]

type Call = {
  icon: string
  question: string
  naive: string
  wrong: string
  actual: string
  note: string
}

const CALLS: Call[] = [
  {
    icon: 'gauge',
    question: 'How sure are we that this line is right?',
    naive: 'Ask the transcriber. It must know how confident it was.',
    wrong: 'Nothing usable comes back per segment, and a number invented by the thing being judged is not a check on it anyway.',
    actual: 'Score the recording instead, from the waveform: how steady the level is, whether it sounds like speech at all, and whether there is enough of it to judge.',
    note: 'Which means the score answers "was this easy to hear", not "is this correct". The two get confused constantly, so the page says it twice.'
  },
  {
    icon: 'choices',
    question: 'The Thai comes back misspelled. Let a language model fix it?',
    naive: 'Hand it the sentence and ask for a better one.',
    wrong: 'An open instruction to improve a sentence is an invitation to rewrite it, translate it, or explain itself. A transcript that has been improved is no longer a transcript.',
    actual: 'Give it several candidate transcriptions of the same moment and ask it to pick the clearest, then fix only misspellings. The instructions forbid translating, reinterpreting and explaining, and the temperature is turned almost all the way down.',
    note: 'And when the call fails, it falls back to the first candidate rather than to an empty line. A transcript with a rough line beats a transcript with a hole in it.'
  },
  {
    icon: 'order',
    question: 'When should the text get cleaned up?',
    naive: 'As soon as each piece comes back, while it is fresh.',
    wrong: 'Every timestamp is attached to the text it came from. Change the text first and the subtitle no longer lines up with the mouth.',
    actual: 'Last. The timeline is stitched back together and settled first, and only then does anything touch the words.',
    note: 'An ordering decision, not a clever one. It costs nothing and it is the difference between subtitles that track and subtitles that drift.'
  },
  {
    icon: 'tag',
    question: 'What about the half-second noises and the person who said one word?',
    naive: 'Drop them. They are noise.',
    wrong: 'Deleting is a judgement made on someone else\'s behalf, silently. When the output looks wrong later, nothing explains what went missing.',
    actual: 'Keep everything and mark it. A segment under three seconds, or a speaker heard for under five seconds in total, is flagged with the reason it was flagged.',
    note: 'So whoever reads the transcript decides what to ignore, and can see exactly what they are ignoring and why.'
  }
]

type Prim =
    | { t: 'path'; d: string }
    | { t: 'circle'; cx: number; cy: number; r: number }
    | { t: 'line'; x1: number; y1: number; x2: number; y2: number }

const ICONS: Record<string, Prim[]> = {
  gauge: [
    {t: 'path', d: 'M4 17.5a8.5 8.5 0 1 1 16 0'},
    {t: 'line', x1: 12, y1: 17.5, x2: 16.5, y2: 11.5},
    {t: 'circle', cx: 12, cy: 17.5, r: 1.3}
  ],
  choices: [
    {t: 'path', d: 'M4 6.5h9'},
    {t: 'path', d: 'M4 12h9'},
    {t: 'path', d: 'M4 17.5h9'},
    {t: 'path', d: 'm16.5 11 2 2 3.5-3.5'}
  ],
  order: [
    {t: 'path', d: 'M3.5 8h13'},
    {t: 'path', d: 'm13.5 5 3 3-3 3'},
    {t: 'path', d: 'M20.5 16h-13'},
    {t: 'path', d: 'm10.5 13-3 3 3 3'}
  ],
  tag: [
    {t: 'path', d: 'M3.5 11.5V4.5h7l10 10-7 7z'},
    {t: 'circle', cx: 7.5, cy: 8.5, r: 1.4}
  ]
}

/** the three weighted parts of the score, as one keyed object so GSAP tweens it */
const bars = reactive<Record<string, number>>({snr: 0, zcr: 0, dur: 0, total: 0})

/** the worked example the bars illustrate: a clean, long enough, speech-shaped clip */
const EXAMPLE = {snr: 1, zcr: 1, dur: 0.84}
const TOTAL = CONF.reduce((sum, c) => sum + c.w * EXAMPLE[c.k as keyof typeof EXAMPLE], 0)

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

/**
 * Two triggers rather than one. Stacked on a phone this section runs to several
 * thousand pixels, so a single observer on the whole thing either never reaches
 * its threshold or fires at the top and finishes the formula long before anyone
 * has scrolled down to it.
 */
const cardsEl = ref<HTMLElement | null>(null)
const confEl = ref<HTMLElement | null>(null)

let cardsTl: gsap.core.Timeline | null = null
let confTl: gsap.core.Timeline | null = null

const primeCards = () => {
  if (!cardsEl.value || reduced()) return
  gsap.set(gsap.utils.toArray('.ec-call', cardsEl.value), {autoAlpha: 0, y: 18})
}

const playCards = () => {
  if (!cardsEl.value) return
  cardsTl?.kill()
  const cards = gsap.utils.toArray('.ec-call', cardsEl.value)

  if (reduced()) {
    gsap.set(cards, {clearProps: 'all'})
    return
  }

  primeCards()
  cardsTl = gsap.timeline()
  cardsTl.to(cards, {autoAlpha: 1, y: 0, duration: 0.4, stagger: 0.14, ease: 'power2.out'})
}

const primeConf = () => {
  if (!confEl.value || reduced()) return
  gsap.set(gsap.utils.toArray('.ec-row', confEl.value), {autoAlpha: 0, x: -12})
  bars.snr = 0
  bars.zcr = 0
  bars.dur = 0
  bars.total = 0
}

const playConf = () => {
  if (!confEl.value) return
  confTl?.kill()
  const rows = gsap.utils.toArray('.ec-row', confEl.value)

  if (reduced()) {
    Object.assign(bars, EXAMPLE, {total: TOTAL})
    gsap.set(rows, {clearProps: 'all'})
    return
  }

  primeConf()
  confTl = gsap.timeline()
  confTl.to(rows, {autoAlpha: 1, x: 0, duration: 0.3, stagger: 0.16, ease: 'power2.out'})
    .to(bars, {...EXAMPLE, duration: 0.9, ease: 'power2.out'}, '<')
    // the sum only starts once the three parts are in, so it reads as a total
    .to(bars, {total: TOTAL, duration: 0.6, ease: 'power1.out'}, '>-0.2')
}

usePlayInView(cardsEl, playCards, primeCards, 0.1)
usePlayInView(confEl, playConf, primeConf, 0.2)

onBeforeUnmount(() => {
  cardsTl?.kill()
  confTl?.kill()
})

</script>

<template>
  <div class="ec">
    <div ref="cardsEl" class="ec__calls">
      <article v-for="c in CALLS" :key="c.question" class="ec-call">
        <header class="ec__chead">
          <span aria-hidden="true" class="ec__ico">
            <svg viewBox="0 0 24 24">
              <template v-for="(p, pi) in (ICONS[c.icon] ?? [])" :key="pi">
                <path v-if="p.t === 'path'" :d="p.d"/>
                <circle v-else-if="p.t === 'circle'" :cx="p.cx" :cy="p.cy" :r="p.r"/>
                <line v-else :x1="p.x1" :x2="p.x2" :y1="p.y1" :y2="p.y2"/>
              </template>
            </svg>
          </span>
          <h3>{{ c.question }}</h3>
        </header>

        <div class="ec__pair">
          <div class="ec__side ec__side--naive">
            <p class="ec__slabel">
              <span aria-hidden="true" class="ec__badge ec__badge--no">
                <svg viewBox="0 0 24 24"><path d="M7 7l10 10"/><path d="M17 7 7 17"/></svg>
              </span>
              The instinct
            </p>
            <p class="ec__stext">{{ c.naive }}</p>
            <p class="ec__why">{{ c.wrong }}</p>
          </div>

          <div class="ec__side ec__side--actual">
            <p class="ec__slabel">
              <span aria-hidden="true" class="ec__badge ec__badge--yes">
                <svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>
              </span>
              What it does
            </p>
            <p class="ec__stext">{{ c.actual }}</p>
          </div>
        </div>

        <p class="ec__note">{{ c.note }}</p>
      </article>
    </div>

    <figure ref="confEl" class="ec__conf">
      <figcaption class="ec__clabel">
        The score, drawn
        <em>three measurements of the recording, weighted, added up</em>
      </figcaption>

      <div class="ec__rows">
        <div v-for="c in CONF" :key="c.k" class="ec-row">
          <span class="ec__rname">
            {{ c.name }}
            <em>{{ c.detail }}</em>
          </span>
          <span class="ec__rtrack">
            <i :class="['ec__rfill', `is-${c.k}`]" :style="{ width: (bars[c.k] * 100) + '%' }"></i>
          </span>
          <span class="ec__rweight">×{{ c.w.toFixed(1) }}</span>
        </div>
      </div>

      <div class="ec__sum">
        <span class="ec__sumlabel">One number on the line</span>
        <span class="ec__sumval">{{ bars.total.toFixed(2) }}</span>
      </div>

      <p class="ec__warn">
        <span aria-hidden="true" class="ec__wico">
          <svg viewBox="0 0 24 24">
            <path d="M12 3.5 21.5 20h-19z"/>
            <path d="M12 10v4.5"/>
            <path d="M12 17.3v.2"/>
          </svg>
        </span>
        Read it as how easy the audio was, not how right the words are. A crisp recording of a
        misheard sentence scores well. That limit is the reason this is drawn rather than left as a
        number in a column.
      </p>
    </figure>

    <p class="ec__close">
      The rest of the work is less interesting and just as necessary: the container it runs in cannot write
      to its own disk, so every cache is redirected and the home directory is moved; the maths libraries are
      pinned to a single thread each so they do not fight over a shared machine; the upload ceiling is a
      setting rather than an assumption; and the hosted transcriber stays switched off by default, so nobody
      runs up a bill by deploying it.
    </p>
  </div>
</template>

<style scoped>
.ec {
  margin: 0;
}

.ec__calls {
  display: grid;
  gap: 0.9rem;
}

.ec-call {
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  background: #fff;
  padding: 1.1rem;
}

.ec__chead {
  display: flex;
  align-items: flex-start;
  gap: 0.7rem;
  margin-bottom: 0.9rem;
}

.ec__ico {
  flex: 0 0 auto;
}

.ec__ico svg {
  width: 1.7rem;
  height: 1.7rem;
  fill: none;
  stroke: #8b5cf6;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ec__chead h3 {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 600;
  color: #111827;
  line-height: 1.4;
}

.ec__pair {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.8rem;
}

.ec__side {
  border-radius: 0.6rem;
  padding: 0.8rem;
}

.ec__side--naive {
  background: #fbfbfd;
}

.ec__side--actual {
  background: #fcfbff;
  border: 1px solid #ede9fe;
}

.ec__slabel {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  margin: 0 0 0.5rem;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: #9ca3af;
}

.ec__badge {
  width: 1.05rem;
  height: 1.05rem;
  border-radius: 999px;
  display: grid;
  place-items: center;
}

.ec__badge svg {
  width: 0.68rem;
  height: 0.68rem;
  fill: none;
  stroke-width: 2.6;
  stroke-linecap: round;
}

.ec__badge--no {
  background: #fee2e2;
}

.ec__badge--no svg {
  stroke: #dc2626;
}

.ec__badge--yes {
  background: #ede9fe;
}

.ec__badge--yes svg {
  stroke: #6d28d9;
}

.ec__stext {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.6;
  color: #111827;
}

.ec__why {
  margin: 0.5rem 0 0;
  font-size: 0.78rem;
  line-height: 1.6;
  color: #9ca3af;
}

.ec__note {
  margin: 0.85rem 0 0;
  padding-top: 0.75rem;
  border-top: 1px solid #f3f4f6;
  font-size: 0.8rem;
  line-height: 1.65;
  color: #4b5563;
}

.ec__conf {
  margin: 1.2rem 0 0;
  border: 1px solid #ddd6fe;
  border-radius: 0.75rem;
  background: #fff;
  padding: 1.1rem;
}

.ec__clabel {
  margin: 0 0 0.9rem;
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: #6d28d9;
}

.ec__clabel em {
  display: block;
  font-style: normal;
  font-weight: 400;
  letter-spacing: 0;
  text-transform: none;
  font-size: 0.76rem;
  color: #9ca3af;
  margin-top: 0.15rem;
}

.ec__rows {
  display: grid;
  gap: 0.7rem;
}

.ec-row {
  display: grid;
  grid-template-columns: 15rem minmax(0, 1fr) 2.6rem;
  align-items: center;
  gap: 0.8rem;
}

.ec__rname {
  font-size: 0.82rem;
  font-weight: 500;
  color: #111827;
}

.ec__rname em {
  display: block;
  font-style: normal;
  font-weight: 400;
  font-size: 0.72rem;
  line-height: 1.5;
  color: #9ca3af;
}

.ec__rtrack {
  position: relative;
  height: 0.9rem;
  border-radius: 0.3rem;
  background: #f6f6fa;
  overflow: hidden;
}

.ec__rfill {
  position: absolute;
  inset: 0 auto 0 0;
  border-radius: 0.3rem;
  background: linear-gradient(90deg, #ddd6fe, #a78bfa);
}

.ec__rfill.is-zcr {
  background: linear-gradient(90deg, #bfdbfe, #60a5fa);
}

.ec__rfill.is-dur {
  background: linear-gradient(90deg, #fde68a, #f59e0b);
}

.ec__rweight {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.8rem;
  font-weight: 600;
  color: #6b7280;
}

.ec__sum {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 1rem;
  margin-top: 1rem;
  padding-top: 0.85rem;
  border-top: 1px solid #f3f4f6;
}

.ec__sumlabel {
  font-size: 0.82rem;
  color: #4b5563;
}

.ec__sumval {
  font-variant-numeric: tabular-nums;
  font-size: 1.5rem;
  font-weight: 700;
  color: #6d28d9;
}

.ec__warn {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  margin: 1rem 0 0;
  padding: 0.8rem 0.9rem;
  border-radius: 0.55rem;
  background: #fffbeb;
  font-size: 0.82rem;
  line-height: 1.65;
  color: #92400e;
}

.ec__wico {
  flex: 0 0 auto;
}

.ec__wico svg {
  width: 1.2rem;
  height: 1.2rem;
  fill: none;
  stroke: #d97706;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ec__close {
  margin: 1.2rem 0 0;
  font-size: 0.85rem;
  line-height: 1.75;
  color: #4b5563;
}

@media (max-width: 820px) {
  .ec__pair {
    grid-template-columns: 1fr;
  }

  .ec-row {
    grid-template-columns: 1fr;
    gap: 0.3rem;
  }

  .ec__rweight {
    text-align: left;
  }
}

@media (max-width: 560px) {
  .ec-call,
  .ec__conf {
    padding: 1rem;
  }
}
</style>
