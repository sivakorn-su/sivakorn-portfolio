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

type Line = { text: string; state?: 'same' | 'add' | 'gone' }

const TRAINED: Line[] = [
  {text: 'Below is an image of a document page.', state: 'same'},
  {text: 'Simply return the markdown representation.', state: 'same'},
  {text: 'RAW_TEXT_START', state: 'same'},
  {text: '(anchor left empty)', state: 'gone'},
  {text: 'RAW_TEXT_END', state: 'same'}
]

const CONVENIENT: Line[] = [
  {text: 'Below is an image of a document page.', state: 'same'},
  {text: 'Simply return the markdown representation.', state: 'same'},
  {text: 'RAW_TEXT_START', state: 'same'},
  {text: 'Page dimensions: 1700 x 2200', state: 'add'},
  {text: '[text blocks recovered by anchor pass]', state: 'add'},
  {text: 'RAW_TEXT_END', state: 'same'}
]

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
            What it was trained on
            <em>the simplified template</em>
          </span>
        </header>
        <div class="pc__lines">
          <p v-for="l in TRAINED" :key="l.text" :class="['pc-line', `is-${l.state}`]">{{ l.text }}</p>
        </div>
        <p class="pc-verdict pc__verdict pc__verdict--good">
          Asked the way it was tuned
        </p>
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
            What the package builds
            <em>the convenient path</em>
          </span>
        </header>
        <div class="pc__lines">
          <p v-for="l in CONVENIENT" :key="l.text" :class="['pc-line', `is-${l.state}`]">{{ l.text }}</p>
        </div>
        <p class="pc-verdict pc__verdict pc__verdict--bad">
          Same weights, different question
        </p>
        <p class="pc-out pc__out pc__out--bad">
          <span aria-hidden="true" class="pc__page">
            <svg viewBox="0 0 24 24">
              <path d="M5.5 3.5h9l4.5 4.5v12.5h-13z"/>
              <path d="M14.5 3.5V8H19"/>
              <path d="M8.5 12h7M8.5 15h3.5M8.5 18h5.5"/>
            </svg>
          </span>
          <code>quietly worse, and no error</code>
        </p>
      </article>
    </div>

    <figcaption class="pc__note">
      Nothing throws. The weights are fine, the JSON still parses, and the transcription is simply less good —
      which is why the model card puts this in bold. The two extra lines on the right are the anchor pass and
      the injected page dimensions, and neither was present in a single training example.
    </figcaption>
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
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  background: #fff;
  padding: 1.1rem;
}

.pc__card--good {
  border-color: #ddd6fe;
}

.pc__card--bad {
  border-color: #fde68a;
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
  background: #f5f3ff;
}

.pc__badge--good svg {
  stroke: #7c3aed;
}

.pc__badge--bad {
  background: #fffbeb;
}

.pc__badge--bad svg {
  stroke: #d97706;
}

.pc__title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #111827;
  line-height: 1.35;
}

.pc__title em {
  display: block;
  font-style: normal;
  font-weight: 400;
  font-size: 0.74rem;
  color: #9ca3af;
}

.pc__lines {
  display: grid;
  gap: 0.25rem;
  background: #fbfbfd;
  border-radius: 0.5rem;
  padding: 0.65rem 0.7rem;
}

.pc-line {
  margin: 0;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.7rem;
  line-height: 1.5;
  color: #6b7280;
  word-break: break-word;
}

.pc-line.is-add {
  color: #92400e;
  background: #fffbeb;
  border-radius: 0.25rem;
  padding: 0.1rem 0.3rem;
  margin: 0 -0.3rem;
}

.pc-line.is-gone {
  color: #a78bfa;
  font-style: italic;
}

.pc__verdict {
  margin: 0.85rem 0 0;
  font-size: 0.78rem;
  font-weight: 600;
}

.pc__verdict--good {
  color: #6d28d9;
}

.pc__verdict--bad {
  color: #b45309;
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
  stroke: #c4b5fd;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.pc__out--bad .pc__page svg {
  stroke: #fcd34d;
}

.pc__out code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.72rem;
  color: #4b5563;
}

.pc__note {
  margin-top: 1.1rem;
  font-size: 0.82rem;
  line-height: 1.65;
  color: #4b5563;
}

@media (max-width: 700px) {
  .pc__pair {
    grid-template-columns: 1fr;
  }
}
</style>
