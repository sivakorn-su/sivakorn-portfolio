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

/** every projection this adapter was told to target, in the order they run */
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

const SETTINGS = [
  {k: 'r', v: '16', note: 'rank of the trained matrices'},
  {k: 'lora_alpha', v: '16', note: 'how loudly they speak'},
  {k: 'lora_dropout', v: '0.05', note: 'during training only'},
  {k: 'bias', v: 'none', note: 'biases left alone'}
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
    <p class="la__lead">What ships, against what it rides on</p>
    <div class="la__bars">
      <div class="la__bar">
        <span class="la__bar-name">Typhoon OCR 7B <em>frozen, not redistributed</em></span>
        <span class="la__bar-track">
          <i class="la-bar-fill la-bar-fill--base"></i>
        </span>
        <span class="la__bar-val">≈ 7B parameters</span>
      </div>
      <div class="la__bar">
        <span class="la__bar-name">This adapter <em>trained, and all that ships</em></span>
        <span class="la__bar-track">
          <i class="la-bar-fill la-bar-fill--lora"></i>
        </span>
        <span class="la__bar-val">190 MB</span>
      </div>
    </div>

    <p class="la__lead">Where it attaches, inside every block</p>
    <div class="la__block">
      <div class="la__group">
        <p class="la__group-name">Self-attention</p>
        <div class="la__projs">
          <span v-for="p in ATTENTION" :key="p.k" class="la-proj">
            <code>{{ p.k }}</code><em>{{ p.label }}</em>
          </span>
        </div>
      </div>

      <span aria-hidden="true" class="la__arrow">→</span>

      <div class="la__group">
        <p class="la__group-name">Feed-forward</p>
        <div class="la__projs">
          <span v-for="p in MLP" :key="p.k" class="la-proj">
            <code>{{ p.k }}</code><em>{{ p.label }}</em>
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
      <p>
        Untouched: the vision tower that looks at the page, the token embeddings, the biases, and every other
        weight in the model. Seven matrices per block learn Thai handwriting; the rest of what the model knows
        stays exactly as it was.
      </p>
    </div>

    <div class="la__settings">
      <span v-for="s in SETTINGS" :key="s.k" class="la-setting">
        <code>{{ s.k }}</code>
        <strong>{{ s.v }}</strong>
        <em>{{ s.note }}</em>
      </span>
    </div>

    <figcaption class="la__note">
      Read from the adapter's own <code>adapter_config.json</code>. No DoRA, no rank-stabilised scaling, no
      quantised variant — a plain LoRA at rank 16, which is the boring choice and the one that made the
      promotion gate.
    </figcaption>
  </figure>
</template>

<style scoped>
.la {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem;
  margin: 0;
}

.la__lead {
  margin: 0 0 0.7rem;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #9ca3af;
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
  color: #111827;
}

.la__bar-name em {
  display: block;
  font-style: normal;
  font-size: 0.72rem;
  color: #9ca3af;
}

.la__bar-track {
  position: relative;
  height: 1.5rem;
  border-radius: 0.35rem;
  background: #f6f6fa;
  overflow: hidden;
}

.la-bar-fill {
  position: absolute;
  inset: 0;
  border-radius: 0.35rem;
}

.la-bar-fill--base {
  background: linear-gradient(90deg, #ddd6fe, #a78bfa);
}

/* 190 MB against a 7B model in bf16 is not a bar you can draw to scale and still
   see, so this is a floor, and the numbers beside it carry the real ratio */
.la-bar-fill--lora {
  width: 2.5%;
  background: linear-gradient(90deg, #f59e0b, #fbbf24);
}

.la__bar-val {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.82rem;
  font-weight: 600;
  color: #6b7280;
}

.la__block {
  display: flex;
  align-items: stretch;
  gap: 0.9rem;
  flex-wrap: wrap;
}

.la__group {
  flex: 1 1 16rem;
  border: 1px dashed #ddd6fe;
  border-radius: 0.6rem;
  padding: 0.8rem;
  background: #fcfbff;
}

.la__group-name {
  margin: 0 0 0.55rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: #6d28d9;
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
  border: 1px solid #ede9fe;
  background: #fff;
  border-radius: 0.45rem;
  padding: 0.35rem 0.55rem;
}

.la-proj code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.76rem;
  font-weight: 600;
  color: #111827;
}

.la-proj em {
  font-style: normal;
  font-size: 0.68rem;
  color: #9ca3af;
}

.la__arrow {
  align-self: center;
  color: #c4b5fd;
}

.la__frozen {
  display: flex;
  align-items: flex-start;
  gap: 0.8rem;
  margin-top: 1.1rem;
  padding: 0.9rem 1rem;
  border-radius: 0.6rem;
  background: #f7f7fa;
}

.la__lock {
  flex: 0 0 auto;
}

.la__lock svg {
  width: 1.3rem;
  height: 1.3rem;
  fill: none;
  stroke: #9ca3af;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.la__frozen p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.65;
  color: #4b5563;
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
  border: 1px solid #f1f1f6;
  border-radius: 0.5rem;
  padding: 0.45rem 0.7rem;
  background: #fcfcfe;
}

.la-setting code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.7rem;
  color: #9ca3af;
}

.la-setting strong {
  font-size: 0.95rem;
  color: #111827;
}

.la-setting em {
  font-style: normal;
  font-size: 0.68rem;
  color: #9ca3af;
}

.la__note {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: 1px solid #f3f4f6;
  font-size: 0.82rem;
  line-height: 1.65;
  color: #4b5563;
}

.la__note code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  background: #f5f3ff;
  border-radius: 0.3rem;
  padding: 0.05rem 0.3rem;
  color: #6d28d9;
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
