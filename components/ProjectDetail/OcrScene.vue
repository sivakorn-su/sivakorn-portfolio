<script lang="ts" setup>
import gsap from 'gsap'
import {DrawSVGPlugin} from 'gsap/DrawSVGPlugin'
import MotionScene from '~/components/ProjectDetail/MotionScene.vue'
import type {SceneBuild} from '~/composables/useMotionScene'

/**
 * A handwritten line going in and one JSON key coming out.
 *
 * No error rates here on purpose. The page quotes two evaluations with two
 * different baselines, and a number without its baseline beside it is the exact
 * mistake that section exists to prevent.
 */

if (import.meta.client) gsap.registerPlugin(DrawSVGPlugin)

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'From handwriting to JSON',
    beats: [
      {label: 'A page written by hand', text: 'No typeface to lean on, vowels stacked above the line, and every writer is their own font.'},
      {label: 'Asked the way it was trained', text: 'The page is resized to 1024px and sent with the exact prompt the adapter was trained on.'},
      {label: 'A small part does the learning', text: 'Typhoon OCR 7B stays frozen. What I trained is the rank-16 LoRA adapter that sits on top of it.'},
      {label: 'One key comes back', text: 'The transcription is returned as JSON under natural_text, so another program can use it directly.'}
    ],
    note: 'The handwriting is drawn for this animation and is not a page from the dataset.',
    page: 'Handwritten page', prompt: 'Training prompt',
    base: 'Typhoon OCR 7B', frozen: 'frozen', lora: 'LoRA', trained: 'trained',
    valid: 'Valid JSON'
  },
  th: {
    title: 'จากลายมือสู่ JSON',
    beats: [
      {label: 'หน้าที่เขียนด้วยมือ', text: 'ไม่มี typeface ให้ยึด สระซ้อนอยู่เหนือบรรทัด และคนเขียนแต่ละคนก็เป็นฟอนต์ของตัวเอง'},
      {label: 'ถามแบบเดียวกับตอนเทรน', text: 'ย่อหน้ากระดาษเป็น 1024px แล้วส่งไปพร้อม prompt ตัวเดียวกับที่ใช้เทรน adapter'},
      {label: 'ส่วนเล็กๆ เป็นตัวเรียนรู้', text: 'Typhoon OCR 7B ถูกแช่แข็งไว้ สิ่งที่ผมเทรนคือ LoRA adapter แบบ rank 16 ที่วางทับข้างบน'},
      {label: 'ได้กลับมาหนึ่ง key', text: 'คำอ่านกลับมาเป็น JSON ใต้ natural_text โปรแกรมอื่นจึงเอาไปใช้ต่อได้เลย'}
    ],
    note: 'ลายมือนี้วาดขึ้นสำหรับแอนิเมชัน ไม่ใช่หน้าจาก dataset',
    page: 'หน้าที่เขียนด้วยมือ', prompt: 'prompt ตอนเทรน',
    base: 'Typhoon OCR 7B', frozen: 'แช่แข็ง', lora: 'LoRA', trained: 'เทรน',
    valid: 'JSON ถูกต้อง'
  }
})

/**
 * "มานี มีนา", as pen strokes in writing order. Each glyph starts at its head,
 * the small loop, the way the letters are actually written.
 */
const head = (x: number) => `M${x + 9} 36a4 4 0 1 0-4 4.2a4 4 0 0 0 4-4.2`
const mo = (x: number) => `${head(x)}c.6 8 .2 15-.4 23a4.2 4.2 0 1 1-4-4.6c6 .4 13 3.4 20 5.6c.8-9 .4-19-.4-29`
const no = (x: number) => `${head(x)}c.8 9 .6 18 .2 27c6-2 11-6 15-9.6a4.2 4.2 0 1 1-1.4 6.6c5-.6 5.4-17 4.2-29`
const aa = (x: number) => `M${x} 38c2-8 14-10 14.6 1c.4 9 .2 16-.4 25`
const ii = (x: number) => `M${x} 24c3-10 17-11 21-1c-7 1.6-14 1.8-21 1M${x + 21} 23c.6-4 .4-8 0-12`

const STROKES = [
  mo(6), aa(40), no(66), ii(70),
  mo(116), ii(118), no(152), aa(188)
]

const CELLS = 24

const build: SceneBuild = ({tl, q, beat, pipe}) => {
  let t = beat(0)
  tl.from(q('.oc-page'), {autoAlpha: 0, y: 20, rotate: -3, duration: 0.6}, t)
    .from(q('.oc-ink'), {drawSVG: '0%', duration: 0.42, stagger: 0.27, ease: 'power1.inOut'}, t + 0.5)

  t = beat(1)
  tl.fromTo(q('.oc-sheet'), {scale: 1.06}, {scale: 1, duration: 0.6, ease: 'power2.inOut'}, t)
    .from(q('.oc-crop'), {autoAlpha: 0, scale: 1.18, duration: 0.6, ease: 'power2.inOut'}, t)
    .from(q('.oc-size'), {autoAlpha: 0, y: 6, duration: 0.3}, t + 0.55)
    .from(q('.oc-prompt'), {autoAlpha: 0, y: 16, duration: 0.45}, t + 1.1)

  t = beat(2)
  pipe(q('.oc-in'), t)
  tl.from(q('.oc-model'), {autoAlpha: 0, duration: 0.4}, t + 0.5)
    .from(q('.oc-cell'), {autoAlpha: 0, duration: 0.25, stagger: {amount: 0.5, grid: [4, 6], from: 'start'}}, t + 0.6)
    .from(q('.oc-lora'), {autoAlpha: 0, y: -34, duration: 0.6, ease: 'back.out(1.5)'}, t + 1.3)
    // the page is read, and the signal passes through both parts
    .fromTo(q('.oc-sheet'), {'--s': 0, '--so': 1}, {'--s': 1, duration: 1.3, ease: 'none', immediateRender: false}, t + 2)
    .to(q('.oc-sheet'), {'--so': 0, duration: 0.2}, t + 3.3)
    .fromTo(q('.oc-cell i'), {opacity: 0}, {
      opacity: 1, duration: 0.25, yoyo: true, repeat: 1, stagger: {amount: 1, grid: [4, 6], from: 'start'}
    }, t + 2)

  t = beat(3)
  pipe(q('.oc-out'), t)
  tl.from(q('.oc-json'), {autoAlpha: 0, x: 20, duration: 0.45}, t + 0.5)
    .from(q('.oc-json code'), {clipPath: 'inset(-10% 100% -10% 0%)', duration: 0.5, stagger: 0.4, ease: 'none'}, t + 0.9)
    .from(q('.oc-valid'), {autoAlpha: 0, scale: 0.7, duration: 0.35, ease: 'back.out(2)'}, t + 2.6)
}
</script>

<template>
  <MotionScene :beats="copy.beats" :build="build" :note="copy.note" :title="copy.title">
    <div class="oc">
      <div class="oc-page">
        <p class="oc-name">{{ copy.page }}</p>
        <div class="oc-frame">
          <div class="oc-sheet">
            <svg aria-hidden="true" viewBox="0 0 212 84">
              <path class="oc-rule" d="M0 68h212"/>
              <path v-for="(d, i) in STROKES" :key="i" :d="d" class="oc-ink"/>
            </svg>
          </div>
          <span aria-hidden="true" class="oc-crop"></span>
          <span class="oc-size">1024px</span>
        </div>
        <p class="oc-prompt">+ {{ copy.prompt }}</p>
      </div>

      <span aria-hidden="true" class="ms-pipe ms-pipe--turn oc-in"></span>

      <div class="oc-model">
        <p class="oc-lora"><strong>{{ copy.lora }}</strong><span>rank 16, {{ copy.trained }}</span></p>
        <div aria-hidden="true" class="oc-cells"><span v-for="n in CELLS" :key="n" class="oc-cell"><i></i></span></div>
        <p class="oc-base"><strong>{{ copy.base }}</strong><span>{{ copy.frozen }}</span></p>
      </div>

      <span aria-hidden="true" class="ms-pipe oc-out"></span>

      <div class="oc-json">
        <pre><code>{</code><code>  <b>"natural_text"</b>:</code><code>    "มานี มีนา"</code><code>}</code></pre>
        <span class="oc-valid">{{ copy.valid }}</span>
      </div>
    </div>
  </MotionScene>
</template>

<style scoped>
.oc {
  display: grid;
  grid-template-columns: minmax(0, 15.5rem) minmax(1.5rem, 1fr) minmax(0, 11rem) minmax(1.5rem, 1fr) minmax(0, 12.5rem);
  gap: 0.75rem;
  align-items: center;
}

.oc-name {
  margin: 0 0 0.6rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-2);
}

.oc-frame {
  position: relative;
  padding: 0.5rem;
}

.oc-sheet {
  --s: 0;
  --so: 0;
  position: relative;
  border-radius: 0.25rem;
  background: var(--surface);
  box-shadow: var(--shadow-md);
  padding: 1rem 0.9rem;
}

/* the read head, travelling down the page */
.oc-sheet::after {
  content: '';
  position: absolute;
  inset-inline: 0;
  top: calc(var(--s) * 100%);
  height: 2px;
  background: var(--accent-link);
  opacity: var(--so);
}

.oc-sheet svg {
  display: block;
  width: 100%;
  overflow: visible;
}

.oc-ink,
.oc-rule {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.oc-ink {
  stroke: var(--chart-7);
  stroke-width: 2.6;
}

.oc-rule {
  stroke: var(--border);
  stroke-width: 1;
}

/* four corners and nothing between them */
.oc-crop {
  --c: var(--accent-link);
  position: absolute;
  inset: 0;
  background:
    linear-gradient(var(--c) 0 0) 0 0 / 0.9rem 2px,
    linear-gradient(var(--c) 0 0) 0 0 / 2px 0.9rem,
    linear-gradient(var(--c) 0 0) 100% 0 / 0.9rem 2px,
    linear-gradient(var(--c) 0 0) 100% 0 / 2px 0.9rem,
    linear-gradient(var(--c) 0 0) 0 100% / 0.9rem 2px,
    linear-gradient(var(--c) 0 0) 0 100% / 2px 0.9rem,
    linear-gradient(var(--c) 0 0) 100% 100% / 0.9rem 2px,
    linear-gradient(var(--c) 0 0) 100% 100% / 2px 0.9rem;
  background-repeat: no-repeat;
}

.oc-size {
  position: absolute;
  right: 0.5rem;
  top: -1.3rem;
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--accent-text);
}

.oc-prompt {
  margin: 0.75rem 0.5rem 0;
  border-radius: 0.35rem;
  padding: 0.35rem 0.6rem;
  background: var(--accent-fill);
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--accent-text-strong);
}

.oc-lora,
.oc-base {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.5rem;
  margin: 0;
  font-size: 0.8rem;
}

.oc-lora {
  border-radius: 0.4rem;
  padding: 0.35rem 0.6rem;
  background: var(--accent-link);
  color: var(--ink-inverse);
}

.oc-base {
  color: var(--ink-2);
}

.oc-base span {
  color: var(--ink-dim);
}

.oc-cells {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 3px;
  margin: 3px 0 0.5rem;
}

.oc-cell {
  height: 1.35rem;
  border-radius: 0.2rem;
  background: var(--border-strong);
  overflow: hidden;
}

.oc-cell i {
  display: block;
  height: 100%;
  background: var(--accent-solid-soft);
  opacity: 0;
}

.oc-json {
  position: relative;
  border: 1px solid var(--border);
  border-radius: 0.6rem;
  background: var(--surface);
  padding: 0.85rem 0.9rem 1.1rem;
}

.oc-json pre {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.8;
  color: var(--ink);
}

.oc-json code {
  display: block;
}

.oc-json b {
  font-weight: 600;
  color: var(--accent-text);
}

.oc-valid {
  position: absolute;
  right: 0.7rem;
  bottom: -0.65rem;
  border-radius: 999px;
  padding: 0.1rem 0.6rem;
  background: var(--ok-solid);
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--on-solid);
}

@media (max-width: 767px) {
  .oc {
    grid-template-columns: 7.75rem minmax(0.75rem, 1fr) 10rem;
    gap: 0.6rem 0.5rem;
  }

  .oc-page {
    grid-column: 1 / -1;
    justify-self: center;
    width: 15.5rem;
  }

  /* the wire turns a corner here: down into the model, then across */
  .oc-in {
    grid-column: 1;
  }

  .oc-model {
    grid-column: 1;
  }

  .oc-out {
    min-width: 0;
  }

  .oc-lora,
  .oc-base {
    flex-wrap: wrap;
    gap: 0 0.5rem;
    font-size: 0.76rem;
  }

  .oc-json {
    padding-inline: 0.65rem;
  }

  .oc-json pre {
    font-size: 0.78rem;
  }
}
</style>
