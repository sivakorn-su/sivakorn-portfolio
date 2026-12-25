<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * The prompt trap, drawn rather than described. Two calls to the same weights,
 * side by side: the shape the adapter was trained on, and the shape the base
 * package builds for you. The second one is the convenient path, and it is the
 * one that quietly degrades the output.
 *
 * Both prompt bodies are the model card's own wording, trimmed to the parts
 * that differ. The diff is the whole point, so the lines that differ carry a
 * marker and the ones that match do not.
 */

const {tm} = useI18n()

type Line = { text: string; state?: 'same' | 'add' | 'gone' }

/**
 * The prompt bodies are the real prompt, so they stay in English in both
 * branches — this is a picture of what is actually sent. Only the two bracketed
 * asides, which are description rather than prompt, are translated.
 */
const TRAINED: Line[] = [
  {text: 'Below is an image of a document page.', state: 'same'},
  {text: 'Simply return the markdown representation.', state: 'same'},
  {text: 'RAW_TEXT_START', state: 'same'},
  {text: '__ANCHOR_EMPTY__', state: 'gone'},
  {text: 'RAW_TEXT_END', state: 'same'}
]

const CONVENIENT: Line[] = [
  {text: 'Below is an image of a document page.', state: 'same'},
  {text: 'Simply return the markdown representation.', state: 'same'},
  {text: 'RAW_TEXT_START', state: 'same'},
  {text: 'Page dimensions: 1700 x 2200', state: 'add'},
  {text: '__ANCHOR_BLOCKS__', state: 'add'},
  {text: 'RAW_TEXT_END', state: 'same'}
]

const copy = tm({
  en: {
    goodTitle: 'What it was trained on',
    goodSub: 'the simplified template',
    badTitle: 'What the package builds',
    badSub: 'the convenient path',
    goodVerdict: 'Asked the way it was tuned',
    badVerdict: 'Same weights, different question',
    badOut: 'quietly worse, and no error',
    anchorEmpty: '(anchor left empty)',
    anchorBlocks: '[text blocks recovered by anchor pass]',
    note: 'Nothing throws. The weights are fine, the JSON still parses, and the transcription is simply less good — which is why the model card puts this in bold. The two extra lines on the right are the anchor pass and the injected page dimensions, and neither was present in a single training example.'
  },
  th: {
    goodTitle: 'แบบที่มันถูกเทรนมา',
    goodSub: 'template แบบง่าย',
    badTitle: 'แบบที่ package สร้างให้',
    badSub: 'ทางที่สะดวก',
    goodVerdict: 'ถามแบบเดียวกับตอนเทรน',
    badVerdict: 'weight ชุดเดิม แต่คนละคำถาม',
    badOut: 'แย่ลงเงียบๆ และไม่มี error',
    anchorEmpty: '(ปล่อย anchor ว่างไว้)',
    anchorBlocks: '[text block ที่ได้จาก anchor pass]',
    note: 'ไม่มีอะไร throw เลย weight ปกติ JSON ยัง parse ผ่าน แต่คำที่อ่านได้ดีน้อยลงเฉยๆ — model card ถึงเขียนเรื่องนี้ตัวหนา สองบรรทัดที่เกินมาฝั่งขวาคือ anchor pass กับขนาดหน้าที่ถูกใส่เข้าไป และไม่มีตัวอย่างตอนเทรนสักตัวที่มีสองอย่างนี้'
  }
})

const lineText = (t: string) =>
    t === '__ANCHOR_EMPTY__' ? copy.value.anchorEmpty
        : t === '__ANCHOR_BLOCKS__' ? copy.value.anchorBlocks
            : t

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
const q = () => (root.value ? gsap.utils.selector(root.value) : null)

const prime = () => {
  const sel = q()
  if (!sel || reduced()) return
  gsap.set(sel('.pc-line'), {autoAlpha: 0, x: -8})
  gsap.set(sel('.pc-verdict'), {autoAlpha: 0, scale: 0.7})
  gsap.set(sel('.pc-out'), {autoAlpha: 0, y: 8})
}

const play = () => {
  const sel = q()
  if (!sel) return
  tl?.kill()

  if (reduced()) {
    gsap.set([sel('.pc-line'), sel('.pc-verdict'), sel('.pc-out')], {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()
  tl.to(sel('.pc-line'), {autoAlpha: 1, x: 0, duration: 0.3, stagger: 0.06, ease: 'power2.out'})
    .to(sel('.pc-verdict'), {autoAlpha: 1, scale: 1, duration: 0.45, stagger: 0.15, ease: 'back.out(2)'}, '>-0.2')
    .to(sel('.pc-out'), {autoAlpha: 1, y: 0, duration: 0.35, stagger: 0.12}, '>-0.25')
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <figure ref="root" class="pc">
    <div class="pc__pair">
      <article class="pc__card pc__card--good">
        <header class="pc__head">
          <span aria-hidden="true" class="pc__badge pc__badge--good">
            <svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>
          </span>
          <span class="pc__title">
            {{ copy.goodTitle }}
            <em>{{ copy.goodSub }}</em>
          </span>
        </header>
        <div class="pc__lines">
          <p v-for="l in TRAINED" :key="l.text" :class="['pc-line', `is-${l.state}`]">{{ lineText(l.text) }}</p>
        </div>
        <p class="pc-verdict pc__verdict pc__verdict--good">{{ copy.goodVerdict }}</p>
        <p class="pc-out pc__out">
          <span aria-hidden="true" class="pc__page">
            <svg viewBox="0 0 24 24">
              <path d="M5.5 3.5h9l4.5 4.5v12.5h-13z"/>
              <path d="M14.5 3.5V8H19"/>
              <path d="M8.5 12h7M8.5 15h7M8.5 18h4"/>
            </svg>
          </span>
          <code>{ "natural_text": "…" }</code>
        </p>
      </article>

      <article class="pc__card pc__card--bad">
        <header class="pc__head">
          <span aria-hidden="true" class="pc__badge pc__badge--bad">
            <svg viewBox="0 0 24 24"><path d="M12 7v7"/><path d="M12 17.2v.2"/></svg>
          </span>
          <span class="pc__title">
            {{ copy.badTitle }}
            <em>{{ copy.badSub }}</em>
          </span>
        </header>
        <div class="pc__lines">
          <p v-for="l in CONVENIENT" :key="l.text" :class="['pc-line', `is-${l.state}`]">{{ lineText(l.text) }}</p>
        </div>
        <p class="pc-verdict pc__verdict pc__verdict--bad">{{ copy.badVerdict }}</p>
        <p class="pc-out pc__out pc__out--bad">
          <span aria-hidden="true" class="pc__page">
            <svg viewBox="0 0 24 24">
              <path d="M5.5 3.5h9l4.5 4.5v12.5h-13z"/>
              <path d="M14.5 3.5V8H19"/>
              <path d="M8.5 12h7M8.5 15h3.5M8.5 18h5.5"/>
            </svg>
          </span>
          <code>{{ copy.badOut }}</code>
        </p>
      </article>
    </div>

    <figcaption class="pc__note">{{ copy.note }}</figcaption>
  </figure>
</template>

<style scoped>
.pc {
  margin: 0;
}

.pc__pair {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

.pc__card {
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  background: var(--surface);
  padding: 1.1rem;
}

.pc__card--good {
  border-color: var(--accent-line);
}

.pc__card--bad {
  border-color: var(--warn-line);
}

.pc__head {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  margin-bottom: 0.85rem;
}

.pc__badge {
  flex: 0 0 auto;
  width: 1.6rem;
  height: 1.6rem;
  border-radius: 999px;
  display: grid;
  place-items: center;
}

.pc__badge svg {
  width: 1rem;
  height: 1rem;
  fill: none;
  stroke-width: 2.2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.pc__badge--good {
  background: var(--accent-fill-soft);
}

.pc__badge--good svg {
  stroke: var(--accent-link);
}

.pc__badge--bad {
  background: var(--warn-fill-soft);
}

.pc__badge--bad svg {
  stroke: var(--warn-icon);
}

.pc__title {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--ink);
  line-height: 1.35;
}

.pc__title em {
  display: block;
  font-style: normal;
  font-weight: 400;
  font-size: 0.74rem;
  color: var(--ink-faint);
}

.pc__lines {
  display: grid;
  gap: 0.25rem;
  background: var(--surface-sunken);
  border-radius: 0.5rem;
  padding: 0.65rem 0.7rem;
}

.pc-line {
  margin: 0;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.7rem;
  line-height: 1.5;
  color: var(--ink-dim);
  word-break: break-word;
}

.pc-line.is-add {
  color: var(--warn-text-strong);
  background: var(--warn-fill-soft);
  border-radius: 0.25rem;
  padding: 0.1rem 0.3rem;
  margin: 0 -0.3rem;
}

.pc-line.is-gone {
  color: var(--accent-icon);
  font-style: italic;
}

.pc__verdict {
  margin: 0.85rem 0 0;
  font-size: 0.78rem;
  font-weight: 600;
}

.pc__verdict--good {
  color: var(--accent-text);
}

.pc__verdict--bad {
  color: var(--warn-text);
}

.pc__out {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0.55rem 0 0;
}

.pc__page svg {
  width: 1.35rem;
  height: 1.35rem;
  fill: none;
  stroke: var(--accent-dim);
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.pc__out--bad .pc__page svg {
  stroke: var(--warn-dim);
}

.pc__out code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.72rem;
  color: var(--ink-muted);
}

.pc__note {
  margin-top: 1.1rem;
  font-size: 0.82rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

@media (max-width: 700px) {
  .pc__pair {
    grid-template-columns: 1fr;
  }
}
</style>
