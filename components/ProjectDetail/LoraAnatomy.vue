<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * What a LoRA adapter actually is, drawn rather than asserted. Numbers come from
 * this adapter's own `adapter_config.json` and the file listing on the Hub.
 *
 * Two things are worth seeing. The first is proportion: the trained part is a
 * rounding error against the frozen model it rides on. The second is placement:
 * the adapter does not touch the vision tower or the embeddings, only the seven
 * projection matrices inside each transformer block.
 */

const {tm} = useI18n()

/**
 * Projection names, setting keys and values stay in English in both branches:
 * they are what appears in `adapter_config.json`, and renaming them would make
 * the page uncheckable against the file it describes.
 */
const ATTENTION = [
  {k: 'q_proj', label: 'query'},
  {k: 'k_proj', label: 'key'},
  {k: 'v_proj', label: 'value'},
  {k: 'o_proj', label: 'output'}
]
const MLP = [
  {k: 'gate_proj', label: 'gate'},
  {k: 'up_proj', label: 'up'},
  {k: 'down_proj', label: 'down'}
]

const copy = tm({
  en: {
    sizeLead: 'What ships, against what it rides on',
    baseName: 'Typhoon OCR 7B',
    baseNote: 'frozen, not redistributed',
    baseVal: '≈ 7B parameters',
    loraName: 'This adapter',
    loraNote: 'trained, and all that ships',
    whereLead: 'Where it attaches, inside every block',
    attention: 'Self-attention',
    feedForward: 'Feed-forward',
    labels: {query: 'query', key: 'key', value: 'value', output: 'output', gate: 'gate', up: 'up', down: 'down'},
    frozen: 'Untouched: the vision tower that looks at the page, the token embeddings, the biases, and every other weight in the model. Seven matrices per block learn Thai handwriting; the rest of what the model knows stays exactly as it was.',
    settings: {
      r: 'rank of the trained matrices',
      lora_alpha: 'how loudly they speak',
      lora_dropout: 'during training only',
      bias: 'biases left alone'
    },
    note: 'Read from the adapter\'s own adapter_config.json. No DoRA, no rank-stabilised scaling, no quantised variant — a plain LoRA at rank 16, which is the boring choice and the one that made the promotion gate.'
  },
  th: {
    sizeLead: 'สิ่งที่ปล่อยออกไป เทียบกับสิ่งที่มันเกาะอยู่',
    baseName: 'Typhoon OCR 7B',
    baseNote: 'แช่แข็งไว้ ไม่ได้แจกจ่ายซ้ำ',
    baseVal: '≈ 7B parameters',
    loraName: 'adapter ตัวนี้',
    loraNote: 'ส่วนที่เทรน และเป็นทั้งหมดที่ปล่อยออกไป',
    whereLead: 'มันไปเกาะตรงไหน ในทุก block',
    attention: 'Self-attention',
    feedForward: 'Feed-forward',
    labels: {query: 'query', key: 'key', value: 'value', output: 'output', gate: 'gate', up: 'up', down: 'down'},
    frozen: 'ไม่ถูกแตะเลย: vision tower ที่มองหน้ากระดาษ, token embeddings, bias และ weight อื่นทั้งหมดในโมเดล มีแค่เจ็ด matrix ต่อ block ที่เรียนลายมือไทย ที่เหลือที่โมเดลรู้อยู่แล้วคงเดิมทุกอย่าง',
    settings: {
      r: 'rank ของ matrix ที่เทรน',
      lora_alpha: 'มันพูดดังแค่ไหน',
      lora_dropout: 'ใช้ตอนเทรนเท่านั้น',
      bias: 'ไม่แตะ bias'
    },
    note: 'อ่านจาก adapter_config.json ของตัวมันเอง ไม่มี DoRA ไม่มี rank-stabilised scaling ไม่มี quantised variant — เป็น LoRA ธรรมดาที่ rank 16 ซึ่งเป็นตัวเลือกที่น่าเบื่อ และเป็นตัวที่ผ่าน promotion gate'
  }
})

const SETTINGS = [
  {k: 'r', v: '16'},
  {k: 'lora_alpha', v: '16'},
  {k: 'lora_dropout', v: '0.05'},
  {k: 'bias', v: 'none'}
]

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
const q = () => (root.value ? gsap.utils.selector(root.value) : null)

const prime = () => {
  const sel = q()
  if (!sel || reduced()) return
  gsap.set(sel('.la-bar-fill'), {scaleX: 0, transformOrigin: 'left center'})
  gsap.set(sel('.la-proj'), {autoAlpha: 0, y: 10})
  gsap.set(sel('.la-setting'), {autoAlpha: 0, y: 8})
  gsap.set(sel('.la-frozen'), {autoAlpha: 0.25})
}

const play = () => {
  const sel = q()
  if (!sel) return
  tl?.kill()

  if (reduced()) {
    gsap.set([sel('.la-bar-fill'), sel('.la-proj'), sel('.la-setting'), sel('.la-frozen')], {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()

  // the size contrast lands first, because it is the whole point
  tl.to(sel('.la-bar-fill'), {scaleX: 1, duration: 0.8, stagger: 0.18, ease: 'power2.out'})
    .to(sel('.la-frozen'), {autoAlpha: 1, duration: 0.4}, 0.2)
    .to(sel('.la-proj'), {autoAlpha: 1, y: 0, duration: 0.35, stagger: 0.07, ease: 'back.out(1.6)'}, 0.5)
    .to(sel('.la-setting'), {autoAlpha: 1, y: 0, duration: 0.3, stagger: 0.06}, '>-0.2')
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <figure ref="root" class="la">
    <p class="la__lead">{{ copy.sizeLead }}</p>
    <div class="la__bars">
      <div class="la__bar">
        <span class="la__bar-name">{{ copy.baseName }} <em>{{ copy.baseNote }}</em></span>
        <span class="la__bar-track">
          <i class="la-bar-fill la-bar-fill--base"></i>
        </span>
        <span class="la__bar-val">{{ copy.baseVal }}</span>
      </div>
      <div class="la__bar">
        <span class="la__bar-name">{{ copy.loraName }} <em>{{ copy.loraNote }}</em></span>
        <span class="la__bar-track">
          <i class="la-bar-fill la-bar-fill--lora"></i>
        </span>
        <span class="la__bar-val">190 MB</span>
      </div>
    </div>

    <p class="la__lead">{{ copy.whereLead }}</p>
    <div class="la__block">
      <div class="la__group">
        <p class="la__group-name">{{ copy.attention }}</p>
        <div class="la__projs">
          <span v-for="p in ATTENTION" :key="p.k" class="la-proj">
            <code>{{ p.k }}</code><em>{{ copy.labels[p.label as keyof typeof copy.labels] }}</em>
          </span>
        </div>
      </div>

      <span aria-hidden="true" class="la__arrow">→</span>

      <div class="la__group">
        <p class="la__group-name">{{ copy.feedForward }}</p>
        <div class="la__projs">
          <span v-for="p in MLP" :key="p.k" class="la-proj">
            <code>{{ p.k }}</code><em>{{ copy.labels[p.label as keyof typeof copy.labels] }}</em>
          </span>
        </div>
      </div>
    </div>

    <div class="la__frozen la-frozen">
      <span aria-hidden="true" class="la__lock">
        <svg viewBox="0 0 24 24">
          <path d="M6.5 10.5h11v9h-11z"/>
          <path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3"/>
        </svg>
      </span>
      <p>{{ copy.frozen }}</p>
    </div>

    <div class="la__settings">
      <span v-for="s in SETTINGS" :key="s.k" class="la-setting">
        <code>{{ s.k }}</code>
        <strong>{{ s.v }}</strong>
        <em>{{ copy.settings[s.k as keyof typeof copy.settings] }}</em>
      </span>
    </div>

    <figcaption class="la__note">{{ copy.note }}</figcaption>
  </figure>
</template>

<style scoped>
.la {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
  margin: 0;
}

.la__lead {
  margin: 0 0 0.7rem;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
  font-weight: 600;
}

.la__lead:not(:first-child) {
  margin-top: 1.6rem;
}

.la__bars {
  display: grid;
  gap: 0.7rem;
}

.la__bar {
  display: grid;
  grid-template-columns: 13rem 1fr 7.5rem;
  align-items: center;
  gap: 0.85rem;
}

.la__bar-name {
  font-size: 0.84rem;
  font-weight: 500;
  color: var(--ink);
}

.la__bar-name em {
  display: block;
  font-style: normal;
  font-size: 0.72rem;
  color: var(--ink-faint);
}

.la__bar-track {
  position: relative;
  height: 1.5rem;
  border-radius: 0.35rem;
  background: var(--surface-well);
  overflow: hidden;
}

.la-bar-fill {
  position: absolute;
  inset: 0;
  border-radius: 0.35rem;
}

.la-bar-fill--base {
  background: linear-gradient(90deg, var(--accent-solid-soft), var(--accent-solid));
}

/* 190 MB against a 7B model in bf16 is not a bar you can draw to scale and still
   see, so this is a floor, and the numbers beside it carry the real ratio */
.la-bar-fill--lora {
  width: 2.5%;
  background: linear-gradient(90deg, var(--warn-solid), var(--warn-solid-soft));
}

.la__bar-val {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ink-dim);
}

.la__block {
  display: flex;
  align-items: stretch;
  gap: 0.9rem;
  flex-wrap: wrap;
}

.la__group {
  flex: 1 1 16rem;
  border: 1px dashed var(--accent-line);
  border-radius: 0.6rem;
  padding: 0.8rem;
  background: var(--accent-fill-soft);
}

.la__group-name {
  margin: 0 0 0.55rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--accent-text);
}

.la__projs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.la-proj {
  display: flex;
  flex-direction: column;
  gap: 0.05rem;
  border: 1px solid var(--accent-fill);
  background: var(--surface);
  border-radius: 0.45rem;
  padding: 0.35rem 0.55rem;
}

.la-proj code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--ink);
}

.la-proj em {
  font-style: normal;
  font-size: 0.68rem;
  color: var(--ink-faint);
}

.la__arrow {
  align-self: center;
  color: var(--accent-dim);
}

.la__frozen {
  display: flex;
  align-items: flex-start;
  gap: 0.8rem;
  margin-top: 1.1rem;
  padding: 0.9rem 1rem;
  border-radius: 0.6rem;
  background: var(--surface-well);
}

.la__lock {
  flex: 0 0 auto;
}

.la__lock svg {
  width: 1.3rem;
  height: 1.3rem;
  fill: none;
  stroke: var(--ink-faint);
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.la__frozen p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.la__settings {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 1.1rem;
}

.la-setting {
  display: flex;
  flex-direction: column;
  gap: 0.05rem;
  border: 1px solid var(--border-soft);
  border-radius: 0.5rem;
  padding: 0.45rem 0.7rem;
  background: var(--surface-sunken);
}

.la-setting code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.7rem;
  color: var(--ink-faint);
}

.la-setting strong {
  font-size: 0.95rem;
  color: var(--ink);
}

.la-setting em {
  font-style: normal;
  font-size: 0.68rem;
  color: var(--ink-faint);
}

.la__note {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-soft);
  font-size: 0.82rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.la__note code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  background: var(--accent-fill-soft);
  border-radius: 0.3rem;
  padding: 0.05rem 0.3rem;
  color: var(--accent-text);
}

@media (max-width: 700px) {
  .la {
    padding: 1rem;
  }

  .la__bar {
    grid-template-columns: 1fr;
    gap: 0.35rem;
  }

  .la__bar-val {
    text-align: left;
  }

  .la__arrow {
    display: none;
  }
}
</style>
