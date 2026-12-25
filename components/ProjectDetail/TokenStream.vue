<script lang="ts" setup>
import {computed,onBeforeUnmount, reactive, ref} from 'vue'
import gsap from 'gsap'
import {SplitText} from 'gsap/SplitText'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * What "turn the text into numbers" actually means, since every other panel on
 * this page leans on it and none of them explain it.
 *
 * The sentence is split with SplitText so each word becomes a box of its own —
 * the shape a tokenizer's output takes. The footnote marker riding on the end is
 * excluded with the plugin's `ignore` option, which is also the point being
 * made: the tokenizer is handed text, not markup.
 *
 * Numbers and coordinates here are invented. The shape of the idea is real; the
 * values would be meaningless either way, since a bge-m3 vector has more than a
 * thousand of them and none are legible on their own.
 */

const NUMS = [0.18, -0.42, 0.07, 0.63, -0.11, 0.29, -0.55, 0.34]

/** where the question lands, and the passages already sitting near it */
const NEIGHBOURS = [
  {x: 30, y: 64}, {x: 52, y: 30}, {x: 74, y: 78}, {x: 96, y: 44},
  {x: 128, y: 26}, {x: 150, y: 70}, {x: 172, y: 38}, {x: 118, y: 86}
]
const HERE = {x: 106, y: 54}

const {tm} = useI18n()

/**
 * The specimen sentence stays in English in both languages, deliberately. The
 * whole panel is a picture of a tokenizer cutting a sentence into word-shaped
 * boxes, and that split is made on spaces — Thai does not use them, so a Thai
 * sentence would arrive as one unbroken box and the demonstration would show
 * nothing. The Thai note says so rather than hiding it.
 */
const copy = tm({
  en: {
    stages: ['Text', 'Tokens', 'Numbers', 'A position'],
    replay: '↻ Replay',
    typedLead: 'What someone typed',
    handedLead: 'What the model is handed',
    placedLead: 'Where that puts it',
    more: '…and about a thousand more',
    chip: 'the question',
    plotAlt: 'A scatter of stored passages with the new question landing among them',
    note: 'A tokenizer cuts text into pieces; the model turns those pieces into one long list of numbers. Nothing in that list means anything on its own — what matters is that two things about the same subject end up with similar lists, which is why a question can find the passage that answers it.',
    foot1: 'Illustrative. Real tokenizers usually cut below the word, so "enterprise" is more often two or three tokens than one.',
    foot2: 'Both of these markers are markup rather than text. They sit outside the boxes because SplitText was told to leave them alone, which is also what the tokenizer does — it is handed the words, not the page they were written on.'
  },
  th: {
    stages: ['ข้อความ', 'token', 'ตัวเลข', 'ตำแหน่ง'],
    replay: '↻ เล่นอีกครั้ง',
    typedLead: 'สิ่งที่มีคนพิมพ์เข้ามา',
    handedLead: 'สิ่งที่โมเดลได้รับ',
    placedLead: 'มันไปอยู่ตรงไหน',
    more: '…และอีกประมาณพันตัว',
    chip: 'คำถาม',
    plotAlt: 'กลุ่มจุดของย่อหน้าที่เก็บไว้ โดยมีคำถามใหม่มาตกอยู่ท่ามกลางพวกมัน',
    note: 'tokenizer ตัดข้อความเป็นชิ้นๆ แล้วโมเดลแปลงชิ้นเหล่านั้นเป็นลิสต์ตัวเลขยาวหนึ่งชุด ไม่มีตัวเลขไหนในลิสต์ที่มีความหมายด้วยตัวเอง สิ่งที่สำคัญคือของสองอย่างที่พูดถึงเรื่องเดียวกันจะได้ลิสต์ที่คล้ายกัน ซึ่งเป็นเหตุผลที่คำถามหาย่อหน้าที่ตอบมันเจอ',
    foot1: 'ประโยคตัวอย่างเป็นภาษาอังกฤษโดยตั้งใจ เพราะภาพนี้แสดงการตัดคำที่อาศัยช่องว่าง ซึ่งภาษาไทยไม่มี ประโยคไทยจะมาเป็นกล่องเดียวยาวๆ และไม่เห็นอะไรเลย ของจริง tokenizer มักตัดละเอียดกว่าระดับคำด้วย "enterprise" จึงมักเป็นสองหรือสาม token ไม่ใช่หนึ่ง',
    foot2: 'เครื่องหมายสองตัวนี้เป็น markup ไม่ใช่ข้อความ มันอยู่นอกกล่องเพราะ SplitText ถูกสั่งให้ปล่อยมันไว้ ซึ่งเป็นสิ่งเดียวกับที่ tokenizer ทำ — มันได้รับคำ ไม่ได้รับหน้ากระดาษที่คำนั้นถูกเขียนลงไป'
  }
})

const stageNames = computed(() => copy.value.stages)
const stage = ref(3)

/** keyed rather than an array: gsap treats an array target as many targets */
const shown = reactive<Record<string, number>>(
    Object.fromEntries(NUMS.map((n, i) => [`n${i}`, n]))
)

const root = ref<HTMLElement | null>(null)
let split: SplitText | null = null
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

let fontsReady = false
if (import.meta.client) {
  document.fonts?.ready.then(() => (fontsReady = true))
}

const ensureSplit = () => {
  if (split) return split
  // splitting against a fallback face measures the wrong widths, and everything
  // re-wraps the moment the real one arrives
  if (!fontsReady) return null
  const line = root.value?.querySelector<HTMLElement>('.ts__line')
  if (!line) return null
  gsap.registerPlugin(SplitText)
  // words, not characters: a token boundary is the thing being shown, and the
  // footnote marker is markup rather than text, so it stays out of the split
  split = SplitText.create(line, {type: 'words', wordsClass: 'ts__tok++', ignore: 'sup'})
  return split
}

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    el,
    nums: gsap.utils.toArray<HTMLElement>('.ts__num', el),
    chip: el.querySelector<HTMLElement>('.ts__chip'),
    here: el.querySelector<SVGElement>('.ts__here'),
    halo: el.querySelector<SVGElement>('.ts__halo'),
    near: gsap.utils.toArray<SVGElement>('.ts__near', el)
  }
}

const prime = () => {
  const p = parts()
  if (!p || reduced()) return
  if (!ensureSplit()) return
  stage.value = 0
  NUMS.forEach((_, i) => (shown[`n${i}`] = 0))
  gsap.set(split?.words ?? [], {autoAlpha: 0})
  gsap.set([p.nums, p.chip], {autoAlpha: 0})
  gsap.set([p.here, p.halo], {autoAlpha: 0})
  gsap.set(p.near, {autoAlpha: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  tl?.kill()

  if (reduced()) {
    stage.value = 3
    NUMS.forEach((n, i) => (shown[`n${i}`] = n))
    gsap.set([p.nums, p.chip, p.here, p.halo, p.near], {clearProps: 'all'})
    return
  }

  if (!ensureSplit()) {
    document.fonts.ready.then(play)
    return
  }
  prime()

  tl = gsap.timeline()

  // 1 → 2: the sentence arrives one token at a time
  tl.call(() => (stage.value = 1))
      .to(split!.words, {
        autoAlpha: 1,
        y: 0,
        rotation: 0,
        duration: 0.9,
        stagger: 0.08,
        ease: 'back',
        startAt: {y: -70, rotation: 'random(-50, 50)'}
      })

  // 2 → 3: the whole thing becomes one row of numbers
  tl.call(() => (stage.value = 2))
      .to(p.nums, {autoAlpha: 1, y: 0, duration: 0.4, stagger: 0.05, startAt: {y: 12}}, '>-0.1')
      .to(shown, {
        ...Object.fromEntries(NUMS.map((n, i) => [`n${i}`, n])),
        duration: 0.7,
        ease: 'power1.out'
      }, '<')

  // 3 → 4: and that row is a place among the passages already stored
  tl.call(() => (stage.value = 3))
      .to(p.near, {autoAlpha: 1, duration: 0.35, stagger: 0.05}, '>-0.1')
      .fromTo(p.chip, {autoAlpha: 0, scale: 0.7}, {autoAlpha: 1, scale: 1, duration: 0.3}, '<')
      .to(p.here, {autoAlpha: 1, duration: 0.3, startAt: {scale: 0.2}, scale: 1, ease: 'back.out(2)'}, '<0.2')
      .to(p.halo, {autoAlpha: 1, duration: 0.5, startAt: {scale: 0.3}, scale: 1, ease: 'power2.out'}, '<0.1')
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => {
  tl?.kill()
  split?.revert()
  split = null
})
</script>

<template>
  <figure ref="root" class="ts">
    <div class="ts__bar">
      <div class="ts__stages">
        <span v-for="(name, i) in stageNames" :key="name" :class="['ts__stage', i <= stage && 'is-on']">
          {{ i + 1 }}. {{ name }}
        </span>
      </div>
      <button class="ts__replay" type="button" @click="play">{{ copy.replay }}</button>
    </div>

    <p class="ts__lead">{{ copy.typedLead }}</p>
    <p class="ts__line">How long do enterprise <sup class="ts__mark">1</sup> customers have to request a refund
      <sup class="ts__mark">2</sup></p>

    <p class="ts__lead">{{ copy.handedLead }}</p>
    <div class="ts__nums">
      <span v-for="(n, i) in NUMS" :key="i" class="ts__num">{{ shown[`n${i}`].toFixed(2) }}</span>
      <span class="ts__more">{{ copy.more }}</span>
    </div>

    <p class="ts__lead">{{ copy.placedLead }}</p>
    <div class="ts__plot">
      <svg role="img" viewBox="0 0 200 104"
           :aria-label="copy.plotAlt">
        <circle v-for="(pt, i) in NEIGHBOURS" :key="i" :cx="pt.x" :cy="pt.y" class="ts__near" r="5"/>
        <circle :cx="HERE.x" :cy="HERE.y" class="ts__halo" r="22"/>
        <circle :cx="HERE.x" :cy="HERE.y" class="ts__here" r="7.5"/>
      </svg>
      <span class="ts__chip">{{ copy.chip }}</span>
    </div>

    <figcaption class="ts__note">
      {{ copy.note }}
      <span class="ts__foot">
        <b>1</b> {{ copy.foot1 }}<br>
        <b>2</b> {{ copy.foot2 }}
      </span>
    </figcaption>
  </figure>
</template>

<style scoped>
.ts {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.ts__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.1rem;
  flex-wrap: wrap;
}

.ts__stages {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
}

.ts__stage {
  color: var(--ink-faint);
  transition: color 0.3s;
}

.ts__stage.is-on {
  color: var(--ink);
  font-weight: 600;
}

.ts__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.ts__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.ts__lead {
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
  margin: 0 0 0.5rem;
}

.ts__lead + * {
  margin-bottom: 1.35rem;
}

/* one box per token, which is the shape the tokenizer's output takes */
.ts__line {
  font-size: 1.15rem;
  line-height: 2.7;
  color: var(--ink);
  margin: 0;
}

.ts__line :deep(.ts__tok) {
  display: inline-block;
  border: 1.5px dashed var(--accent-dim);
  background: var(--accent-fill-soft);
  border-radius: 0.55rem;
  padding: 0.4rem 0.7rem;
  margin: 0.2rem 0.15rem;
}

.ts__mark {
  color: var(--ink-faint);
  line-height: 0;
  font-size: 0.72em;
  /* the space before it is what lets SplitText's `ignore` keep it out of a token
     box; this pulls it back visually without removing that boundary */
  margin-left: -0.3em;
}

.ts__nums {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.ts__num {
  font-variant-numeric: tabular-nums;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--accent-text);
  background: var(--accent-fill-soft);
  border-radius: 0.35rem;
  padding: 0.25rem 0.5rem;
  min-width: 3.2rem;
  text-align: center;
}

.ts__more {
  font-size: 0.78rem;
  color: var(--ink-faint);
}

.ts__plot {
  position: relative;
  background: var(--surface-sunken);
  border: 1px solid var(--surface-well);
  border-radius: 0.6rem;
  padding: 0.5rem;
}

.ts__plot svg {
  display: block;
  width: 100%;
  height: auto;
}

.ts__near {
  fill: var(--accent-dim);
}

.ts__here {
  fill: var(--warn-solid);
  transform-box: fill-box;
  transform-origin: center;
}

.ts__halo {
  fill: none;
  stroke: var(--warn-solid);
  stroke-width: 2;
  stroke-dasharray: 5 5;
  opacity: 0.6;
  transform-box: fill-box;
  transform-origin: center;
}

.ts__chip {
  position: absolute;
  right: 0.8rem;
  top: 0.8rem;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--warn-text);
  background: var(--warn-fill-soft);
  border: 1px solid var(--warn-line);
  border-radius: 999px;
  padding: 0.15rem 0.55rem;
}

.ts__note {
  margin-top: 1.1rem;
  font-size: 0.85rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.ts__foot {
  display: block;
  margin-top: 0.45rem;
  color: var(--ink-faint);
  font-size: 0.8rem;
  line-height: 1.55;
}

@media (max-width: 767px) {
  .ts {
    padding: 1rem;
  }

  .ts__line {
    font-size: 1rem;
    line-height: 2.5;
  }

  .ts__num {
    min-width: 2.9rem;
    font-size: 0.76rem;
  }
}
</style>
