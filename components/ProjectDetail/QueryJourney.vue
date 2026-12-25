<script lang="ts" setup>
import {computed,onBeforeUnmount, reactive, ref} from 'vue'
import gsap from 'gsap'
import {TextPlugin} from 'gsap/TextPlugin'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * The other diagrams on this page describe the machinery. This one follows a
 * single question through it, which is the part anyone can check against their
 * own intuition: ask, search, answer, and the sources the answer leaned on.
 *
 * Played rather than scrubbed. Two pinned sections already own a lot of this
 * page's scroll, and typing reads better at its own pace than at the reader's.
 *
 * The question, the passages and the scores are made up — plausible shapes for
 * a business knowledge base, not output from the real system.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    question: 'How long do enterprise customers have to request a refund?',
    answer: 'Enterprise customers have 30 days from the invoice date to request a refund.',
    passages: ['Refund policy', 'Enterprise terms', 'Shipping FAQ', 'Onboarding guide'],
    stages: ['Ask', 'Embed', 'Retrieve', 'Answer'],
    replay: '↻ Replay',
    whoAsk: 'Question',
    whoAnswer: 'Answer',
    indexLead: 'Closest passages LightRAG brought back',
    cites: 'Grounded in Refund policy p. 2 and Enterprise terms p. 7',
    caption: 'The two passages that scored highest are the only ones folded into the prompt. The rest of the knowledge base never reaches the model, which is what keeps the prompt small enough to stay affordable.',
    note: 'Illustrative question and scores — not output from the real system.'
  },
  th: {
    question: 'ลูกค้าองค์กรมีเวลากี่วันในการขอคืนเงิน',
    answer: 'ลูกค้าองค์กรมีเวลา 30 วันนับจากวันที่ในใบแจ้งหนี้ในการขอคืนเงิน',
    passages: ['นโยบายคืนเงิน', 'เงื่อนไขสำหรับองค์กร', 'คำถามที่พบบ่อยเรื่องการจัดส่ง', 'คู่มือเริ่มต้นใช้งาน'],
    stages: ['ถาม', 'แปลงเป็นเวกเตอร์', 'ค้นคืน', 'ตอบ'],
    replay: '↻ เล่นอีกครั้ง',
    whoAsk: 'คำถาม',
    whoAnswer: 'คำตอบ',
    indexLead: 'ย่อหน้าที่ใกล้ที่สุดที่ LightRAG ดึงกลับมา',
    cites: 'อ้างอิงจาก นโยบายคืนเงิน หน้า 2 และ เงื่อนไขสำหรับองค์กร หน้า 7',
    caption: 'มีแค่สองย่อหน้าที่ได้คะแนนสูงสุดเท่านั้นที่ถูกพับเข้าไปใน prompt ส่วนที่เหลือของคลังความรู้ไปไม่ถึงโมเดลเลย ซึ่งเป็นสิ่งที่ทำให้ prompt เล็กพอจะจ่ายไหว',
    note: 'คำถามและคะแนนเป็นตัวอย่าง ไม่ใช่ผลลัพธ์จากระบบจริง'
  }
})

const QUESTION = computed(() => copy.value.question)
const ANSWER = computed(() => copy.value.answer)

/** scores and page numbers are the same in both languages; only the names change */
const PASSAGE_SHAPE = [
  {locus: 'p. 2', score: 0.89, hit: true},
  {locus: 'p. 7', score: 0.81, hit: true},
  {locus: 'p. 1', score: 0.34, hit: false},
  {locus: 'p. 5', score: 0.28, hit: false}
]

const passages = computed(() => PASSAGE_SHAPE.map((x, i) => ({...x, name: copy.value.passages[i]})))

const stageNames = computed(() => copy.value.stages)
const stage = ref(3)

/**
 * What the score chips currently read, tweened up from zero on replay. Keyed
 * rather than an array on purpose: gsap treats an array target as a list of
 * separate targets, so tweening one index of it does not do what it looks like.
 */
const shown = reactive<Record<string, number>>(
    Object.fromEntries(PASSAGE_SHAPE.map((p, i) => [`s${i}`, p.score]))
)

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    el,
    question: el.querySelector<HTMLElement>('.qj__typed'),
    answer: el.querySelector<HTMLElement>('.qj__answered'),
    answerRow: el.querySelector<HTMLElement>('.qj__row--answer'),
    scan: el.querySelector<HTMLElement>('.qj__scan'),
    rows: gsap.utils.toArray<HTMLElement>('.qj__passage', el)
  }
}

/**
 * The finished text is server-rendered, so the panel is readable and indexable
 * before any of this runs. Emptying it here is what gives the typing something
 * to type — and only ever on the client, once we know we are going to animate.
 */
const prime = () => {
  const p = parts()
  if (!p || reduced()) return

  p.question!.textContent = ''
  p.answer!.textContent = ''
  PASSAGE_SHAPE.forEach((_, i) => (shown[`s${i}`] = 0))
  stage.value = 0

  gsap.set(p.rows, {opacity: 0.45})
  gsap.set(p.answerRow, {autoAlpha: 0, y: 12})
  gsap.set(p.scan, {scaleY: 0, opacity: 1, transformOrigin: 'top center'})
}

const play = () => {
  const p = parts()
  if (!p) return

  tl?.kill()

  if (reduced()) {
    p.question!.textContent = QUESTION.value
    p.answer!.textContent = ANSWER.value
    PASSAGE_SHAPE.forEach((s, i) => (shown[`s${i}`] = s.score))
    stage.value = 3
    gsap.set([p.rows, p.answerRow], {clearProps: 'all'})
    return
  }

  prime()

  tl = gsap.timeline()

  // 1. the question is typed, one character at a time
  tl.to(p.question, {duration: 1.5, ease: 'none', text: {value: QUESTION.value, delimiter: ''}})

  // 2. it becomes a vector — a beat, held just long enough to read the label
  tl.call(() => (stage.value = 1))
    .to({}, {duration: 0.5})

  // 3. the index is swept, and each passage resolves to a score as it is passed
  tl.call(() => (stage.value = 2))
    .to(p.scan, {scaleY: 1, duration: 0.9, ease: 'power1.inOut'}, '<')

  passages.value.forEach((passage, i) => {
    const at = `<${i ? 0.16 : 0.1}`
    tl.to(shown, {[`s${i}`]: passage.score, duration: 0.5, ease: 'power1.out'}, at)
      .to(p.rows[i], {opacity: passage.hit ? 1 : 0.5, duration: 0.4}, '<')
  })

  tl.to(p.scan, {opacity: 0, duration: 0.3}, '>-0.1')

  // 4. only the passages that matched reach the answer
  tl.call(() => (stage.value = 3))
    .to(p.answerRow, {autoAlpha: 1, y: 0, duration: 0.45, ease: 'power2.out'}, '<')
    .to(p.answer, {duration: 1.6, ease: 'none', text: {value: ANSWER.value, delimiter: ''}}, '<0.2')
}

if (import.meta.client) gsap.registerPlugin(TextPlugin)

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <figure ref="root" class="qj">
    <div class="qj__bar">
      <div class="qj__stages">
        <span v-for="(name, i) in stageNames" :key="name" :class="['qj__stage', i <= stage && 'is-on']">
          {{ i + 1 }}. {{ name }}
        </span>
      </div>
      <button class="qj__replay" type="button" @click="play">{{ copy.replay }}</button>
    </div>

    <div class="qj__row qj__row--ask">
      <span class="qj__who">{{ copy.whoAsk }}</span>
      <p class="qj__bubble qj__bubble--user">
        <span class="qj__typed">{{ QUESTION }}</span><span v-if="stage === 0" aria-hidden="true" class="qj__caret"></span>
      </p>
    </div>

    <div class="qj__index">
      <p class="qj__lead">{{ copy.indexLead }}</p>
      <div class="qj__list">
        <span aria-hidden="true" class="qj__scan"></span>
        <div v-for="(passage, i) in passages" :key="passage.name" :class="['qj__passage', passage.hit && 'is-hit']">
          <span class="qj__passage-name">{{ passage.name }}</span>
          <span class="qj__passage-locus">{{ passage.locus }}</span>
          <span class="qj__passage-score">{{ shown[`s${i}`].toFixed(2) }}</span>
        </div>
      </div>
    </div>

    <div class="qj__row qj__row--answer">
      <span class="qj__who">{{ copy.whoAnswer }}</span>
      <p class="qj__bubble qj__bubble--bot">
        <span class="qj__answered">{{ ANSWER }}</span>
      </p>
      <p class="qj__cites">{{ copy.cites }}</p>
    </div>

    <figcaption class="qj__caption">
      {{ copy.caption }}
      <span class="qj__note">{{ copy.note }}</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.qj {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.qj__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.1rem;
  flex-wrap: wrap;
}

.qj__stages {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
}

.qj__stage {
  color: var(--ink-faint);
  transition: color 0.3s;
}

.qj__stage.is-on {
  color: var(--ink);
  font-weight: 600;
}

.qj__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.qj__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.qj__row {
  position: relative;
}

.qj__who {
  display: block;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
  margin-bottom: 0.35rem;
}

.qj__bubble {
  margin: 0;
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  font-size: 0.95rem;
  line-height: 1.6;
  min-height: 2.9rem;
}

.qj__bubble--user {
  background: var(--accent-fill-soft);
  border: 1px solid var(--accent-line);
  color: var(--ink-2);
}

.qj__bubble--bot {
  background: var(--warn-fill-soft);
  border: 1px solid var(--warn-line);
  color: var(--ink-2);
}

.qj__caret {
  display: inline-block;
  width: 2px;
  height: 1em;
  vertical-align: text-bottom;
  background: var(--accent-link);
  margin-left: 2px;
  animation: qj-blink 1s steps(1) infinite;
}

@keyframes qj-blink {
  50% {
    opacity: 0;
  }
}

.qj__index {
  margin: 1.1rem 0;
}

.qj__lead {
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
  margin: 0 0 0.45rem;
}

.qj__list {
  position: relative;
  border: 1px solid var(--border-soft);
  border-radius: 0.6rem;
  overflow: hidden;
}

/* the sweep down the index while each passage resolves to a score */
.qj__scan {
  position: absolute;
  inset: 0;
  opacity: 0;
  background: linear-gradient(180deg, rgb(var(--c-accent-link) / 0.09), rgb(var(--c-accent-link) / 0));
  pointer-events: none;
}

.qj__passage {
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: center;
  gap: 0.75rem;
  padding: 0.6rem 0.85rem;
  font-size: 0.88rem;
  color: var(--ink-muted);
}

.qj__passage + .qj__passage {
  border-top: 1px solid var(--border-soft);
}

.qj__passage.is-hit {
  background: var(--accent-fill-soft);
  color: var(--ink);
}

.qj__passage-name {
  font-weight: 500;
}

.qj__passage-locus {
  color: var(--ink-faint);
  font-size: 0.8rem;
}

.qj__passage-score {
  font-variant-numeric: tabular-nums;
  font-weight: 600;
  color: var(--ink-dim);
  min-width: 2.6rem;
  text-align: right;
}

.qj__passage.is-hit .qj__passage-score {
  color: var(--accent-link);
}

.qj__cites {
  margin: 0.45rem 0 0;
  font-size: 0.8rem;
  color: var(--ink-faint);
}

.qj__caption {
  margin-top: 1.1rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.qj__note {
  display: block;
  margin-top: 0.35rem;
  color: var(--ink-faint);
  font-size: 0.8rem;
}

@media (max-width: 767px) {
  .qj {
    padding: 1rem;
  }

  .qj__passage {
    grid-template-columns: 1fr auto;
    row-gap: 0.15rem;
  }

  .qj__passage-locus {
    grid-column: 1;
  }

  .qj__passage-score {
    grid-row: 1 / span 2;
    grid-column: 2;
  }
}
</style>
