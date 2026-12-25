<script lang="ts" setup>
import {computed, onBeforeUnmount, reactive, ref} from 'vue'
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

const {tm} = useI18n()

const copy = tm({
  en: {
    conf: [
      {k: 'snr', w: 0.5, name: 'Is the level steady?', detail: 'Average loudness against how much it wavers. A steady signal scores near one.'},
      {k: 'zcr', w: 0.2, name: 'Does it sound like speech?', detail: 'How often the waveform crosses zero. Inside the range voices sit in, full marks; outside it, half.'},
      {k: 'dur', w: 0.3, name: 'Is there enough of it?', detail: 'Anything up to five seconds scores in proportion. A very short clip cannot score well.'}
    ],
    calls: [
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
    ],
    instinct: 'The instinct',
    whatItDoes: 'What it does',
    confLead: 'The score, drawn',
    confSub: 'three measurements of the recording, weighted, added up',
    sumLabel: 'One number on the line',
    warn: 'Read it as how easy the audio was, not how right the words are. A crisp recording of a misheard sentence scores well. That limit is the reason this is drawn rather than left as a number in a column.',
    close: 'The rest of the work is less interesting and just as necessary: the container it runs in cannot write to its own disk, so every cache is redirected and the home directory is moved; the maths libraries are pinned to a single thread each so they do not fight over a shared machine; the upload ceiling is a setting rather than an assumption; and the hosted transcriber stays switched off by default, so nobody runs up a bill by deploying it.'
  },
  th: {
    conf: [
      {k: 'snr', w: 0.5, name: 'ระดับเสียงนิ่งไหม', detail: 'ความดังเฉลี่ยเทียบกับความแกว่ง สัญญาณที่นิ่งจะได้คะแนนใกล้หนึ่ง'},
      {k: 'zcr', w: 0.2, name: 'ฟังดูเหมือนเสียงพูดไหม', detail: 'คลื่นตัดผ่านศูนย์บ่อยแค่ไหน อยู่ในช่วงที่เสียงคนอยู่ได้เต็ม นอกช่วงได้ครึ่งเดียว'},
      {k: 'dur', w: 0.3, name: 'มีเสียงมากพอไหม', detail: 'ไม่เกินห้าวินาทีคิดตามสัดส่วน คลิปที่สั้นมากจะได้คะแนนดีไม่ได้'}
    ],
    calls: [
      {
        icon: 'gauge',
        question: 'เรามั่นใจแค่ไหนว่าบรรทัดนี้ถูก',
        naive: 'ก็ถามตัวถอดเสียงสิ มันต้องรู้ว่ามันมั่นใจแค่ไหน',
        wrong: 'มันไม่ได้คืนอะไรที่ใช้ได้มาเป็นราย segment และตัวเลขที่คนถูกตัดสินคิดขึ้นเองก็ไม่ใช่การตรวจสอบอยู่ดี',
        actual: 'ให้คะแนนตัวไฟล์เสียงแทน วัดจากคลื่น: ระดับเสียงนิ่งแค่ไหน ฟังดูเป็นเสียงพูดหรือเปล่า และมีเสียงมากพอจะตัดสินไหม',
        note: 'แปลว่าคะแนนนี้ตอบว่า "ฟังง่ายไหม" ไม่ใช่ "ถูกไหม" สองอย่างนี้คนสับสนกันตลอด หน้านี้เลยพูดซ้ำสองรอบ'
      },
      {
        icon: 'choices',
        question: 'ภาษาไทยที่ได้มาสะกดผิด ให้ language model แก้เลยไหม',
        naive: 'ก็ส่งประโยคไปแล้วขอให้เขียนใหม่ให้ดีขึ้น',
        wrong: 'คำสั่งเปิดกว้างว่า "ทำให้ดีขึ้น" คือการเชิญให้มันเขียนใหม่ แปล หรืออธิบายตัวเอง transcript ที่ถูกทำให้ดีขึ้นแล้วก็ไม่ใช่ transcript อีกต่อไป',
        actual: 'ส่งคำอ่านหลายตัวเลือกของช่วงเดียวกันไปให้ แล้วขอให้เลือกตัวที่ชัดที่สุด และแก้เฉพาะคำสะกดผิด คำสั่งห้ามแปล ห้ามตีความใหม่ ห้ามอธิบาย และหรี่ temperature ลงเกือบสุด',
        note: 'และเวลาเรียกไม่สำเร็จ มันถอยไปใช้ตัวเลือกแรกแทนที่จะปล่อยบรรทัดว่าง transcript ที่มีบรรทัดหยาบๆ ดีกว่า transcript ที่มีรูโหว่'
      },
      {
        icon: 'order',
        question: 'ควรเก็บกวาดข้อความตอนไหน',
        naive: 'ทันทีที่แต่ละชิ้นกลับมา ตอนที่ยังสดๆ',
        wrong: 'ทุก timestamp ผูกอยู่กับข้อความที่มันมาจาก แก้ข้อความก่อนแล้ว subtitle ก็ไม่ตรงกับปากอีกต่อไป',
        actual: 'ทำท้ายสุด เย็บเส้นเวลากลับมาให้นิ่งก่อน แล้วค่อยมีอะไรไปแตะคำ',
        note: 'เป็นการตัดสินใจเรื่องลำดับ ไม่ใช่เรื่องฉลาด มันไม่มีต้นทุนอะไรเลย และเป็นเส้นแบ่งระหว่าง subtitle ที่ตรงกับ subtitle ที่เลื่อน'
      },
      {
        icon: 'tag',
        question: 'แล้วเสียงแวบครึ่งวินาที กับคนที่พูดคำเดียวล่ะ',
        naive: 'ทิ้งไปสิ มันคือ noise',
        wrong: 'การลบคือการตัดสินใจแทนคนอื่นแบบเงียบๆ พอผลลัพธ์ดูแปลกทีหลัง ก็ไม่มีอะไรอธิบายว่าอะไรหายไป',
        actual: 'เก็บไว้ทั้งหมดแล้วติดป้าย segment ที่สั้นกว่าสามวินาที หรือคนที่พูดรวมกันไม่ถึงห้าวินาที จะถูกติดป้ายพร้อมเหตุผลที่ติด',
        note: 'คนที่อ่าน transcript จึงเป็นคนตัดสินเองว่าจะไม่สนใจอะไร และเห็นชัดว่ากำลังไม่สนใจอะไรอยู่ เพราะอะไร'
      }
    ],
    instinct: 'สัญชาตญาณแรก',
    whatItDoes: 'ของจริงทำแบบนี้',
    confLead: 'คะแนนนั้น วาดออกมา',
    confSub: 'สามการวัดจากไฟล์เสียง ถ่วงน้ำหนัก แล้วบวกกัน',
    sumLabel: 'เหลือเลขเดียวบนบรรทัด',
    warn: 'อ่านมันว่าเสียงฟังง่ายแค่ไหน ไม่ใช่คำถูกแค่ไหน ไฟล์ที่อัดมาคมชัดของประโยคที่ฟังผิดก็ได้คะแนนดี ข้อจำกัดตรงนี้แหละคือเหตุผลที่ต้องวาดออกมา แทนที่จะปล่อยเป็นตัวเลขในคอลัมน์',
    close: 'งานที่เหลือน่าสนใจน้อยกว่าและจำเป็นพอกัน: container ที่มันรันอยู่เขียนดิสก์ตัวเองไม่ได้ ทุก cache เลยถูกเปลี่ยนทาง และย้าย home directory; library คณิตศาสตร์ถูก pin ให้ใช้ thread เดียวจะได้ไม่แย่งเครื่องที่ใช้ร่วมกัน; เพดานอัปโหลดเป็นค่าที่ตั้งได้ ไม่ใช่ค่าที่สมมติเอา; และตัวถอดเสียงแบบ hosted ปิดไว้เป็นค่าเริ่มต้น จะได้ไม่มีใครเผลอ deploy แล้วโดนบิล'
  }
})

type Call = {
  icon: string
  question: string
  naive: string
  wrong: string
  actual: string
  note: string
}

const CONF = computed(() => copy.value.conf)
const CALLS = computed(() => copy.value.calls as Call[])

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
/** the weights are the same in both languages, so the total is fixed */
const TOTAL = copy.value.conf.reduce((sum, c) => sum + c.w * EXAMPLE[c.k as keyof typeof EXAMPLE], 0)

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
              {{ copy.instinct }}
            </p>
            <p class="ec__stext">{{ c.naive }}</p>
            <p class="ec__why">{{ c.wrong }}</p>
          </div>

          <div class="ec__side ec__side--actual">
            <p class="ec__slabel">
              <span aria-hidden="true" class="ec__badge ec__badge--yes">
                <svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>
              </span>
              {{ copy.whatItDoes }}
            </p>
            <p class="ec__stext">{{ c.actual }}</p>
          </div>
        </div>

        <p class="ec__note">{{ c.note }}</p>
      </article>
    </div>

    <figure ref="confEl" class="ec__conf">
      <figcaption class="ec__clabel">
        {{ copy.confLead }}
        <em>{{ copy.confSub }}</em>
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
        <span class="ec__sumlabel">{{ copy.sumLabel }}</span>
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
        {{ copy.warn }}
      </p>
    </figure>

    <p class="ec__close">{{ copy.close }}</p>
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
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  background: var(--surface);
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
  stroke: var(--accent-icon);
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ec__chead h3 {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 600;
  color: var(--ink);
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
  background: var(--surface-sunken);
}

.ec__side--actual {
  background: var(--accent-fill-soft);
  border: 1px solid var(--accent-fill);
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
  color: var(--ink-faint);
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
  background: var(--danger-fill);
}

.ec__badge--no svg {
  stroke: var(--danger-text);
}

.ec__badge--yes {
  background: var(--accent-fill);
}

.ec__badge--yes svg {
  stroke: var(--accent-text);
}

.ec__stext {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.6;
  color: var(--ink);
}

.ec__why {
  margin: 0.5rem 0 0;
  font-size: 0.78rem;
  line-height: 1.6;
  color: var(--ink-faint);
}

.ec__note {
  margin: 0.85rem 0 0;
  padding-top: 0.75rem;
  border-top: 1px solid var(--border-soft);
  font-size: 0.8rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.ec__conf {
  margin: 1.2rem 0 0;
  border: 1px solid var(--accent-line);
  border-radius: 0.75rem;
  background: var(--surface);
  padding: 1.1rem;
}

.ec__clabel {
  margin: 0 0 0.9rem;
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--accent-text);
}

.ec__clabel em {
  display: block;
  font-style: normal;
  font-weight: 400;
  letter-spacing: 0;
  text-transform: none;
  font-size: 0.76rem;
  color: var(--ink-faint);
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
  color: var(--ink);
}

.ec__rname em {
  display: block;
  font-style: normal;
  font-weight: 400;
  font-size: 0.72rem;
  line-height: 1.5;
  color: var(--ink-faint);
}

.ec__rtrack {
  position: relative;
  height: 0.9rem;
  border-radius: 0.3rem;
  background: var(--surface-well);
  overflow: hidden;
}

.ec__rfill {
  position: absolute;
  inset: 0 auto 0 0;
  border-radius: 0.3rem;
  background: linear-gradient(90deg, var(--accent-solid-soft), var(--accent-solid));
}

.ec__rfill.is-zcr {
  background: linear-gradient(90deg, var(--info-solid-soft), var(--info-solid));
}

.ec__rfill.is-dur {
  background: linear-gradient(90deg, var(--warn-solid-soft), var(--warn-solid));
}

.ec__rweight {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-dim);
}

.ec__sum {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 1rem;
  margin-top: 1rem;
  padding-top: 0.85rem;
  border-top: 1px solid var(--border-soft);
}

.ec__sumlabel {
  font-size: 0.82rem;
  color: var(--ink-muted);
}

.ec__sumval {
  font-variant-numeric: tabular-nums;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--accent-text);
}

.ec__warn {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  margin: 1rem 0 0;
  padding: 0.8rem 0.9rem;
  border-radius: 0.55rem;
  background: var(--warn-fill-soft);
  font-size: 0.82rem;
  line-height: 1.65;
  color: var(--warn-text-strong);
}

.ec__wico {
  flex: 0 0 auto;
}

.ec__wico svg {
  width: 1.2rem;
  height: 1.2rem;
  fill: none;
  stroke: var(--warn-icon);
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ec__close {
  margin: 1.2rem 0 0;
  font-size: 0.85rem;
  line-height: 1.75;
  color: var(--ink-muted);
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
