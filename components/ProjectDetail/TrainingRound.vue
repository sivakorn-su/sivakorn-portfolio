<script lang="ts" setup>
import {onBeforeUnmount, reactive, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * One attempt at training, with the gate that judged it.
 *
 * This is its own component for a timing reason rather than a structural one.
 * Run as one timeline inside the parent, the second round's gate would not begin
 * until roughly fifteen seconds in — long after a reader has scrolled past it.
 * Each round now waits for its own arrival on screen.
 */

type Check = { label: string; pass: boolean; why: string }

type Round = {
  tag: string
  branch: string
  title: string
  idea: string
  setup: { k: string; v: string }[]
  compared: string
  scope: string
  metrics: { label: string; before: number; after: number; dp: number; better: 'higher' | 'lower' }[]
  checks: Check[]
  verdict: string
  verdictNote: string
  shipped: boolean
}

const props = defineProps<{ round: Round }>()

const {tm} = useI18n()

/** the panel's own chrome; the round's content comes from whoever renders it */
const copy = tm({
  en: {outcome: 'What came out', gate: 'The gate', gateSub: 'all four, or it does not ship', before: 'before', after: 'after'},
  th: {outcome: 'ผลที่ออกมา', gate: 'ด่านตรวจ', gateSub: 'ครบทั้งสี่ข้อ ไม่งั้นไม่ปล่อย', before: 'ก่อน', after: 'หลัง'}
})

/** keyed rather than an array, because GSAP reads an array target as many targets */
const num = reactive<Record<string, number>>(
    Object.fromEntries(props.round.metrics.flatMap((m, i) => [[`b${i}`, m.before], [`a${i}`, m.after]]))
)

const moved = (m: Round['metrics'][number]) => {
  if (m.after === m.before) return ''
  const better = m.better === 'lower' ? m.after < m.before : m.after > m.before
  return better ? 'is-good' : 'is-bad'
}

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
const q = () => (root.value ? gsap.utils.selector(root.value) : null)

const settle = () => props.round.metrics.forEach((m, i) => {
  num[`b${i}`] = m.before
  num[`a${i}`] = m.after
})

const prime = () => {
  const sel = q()
  if (!sel || reduced()) return
  gsap.set(sel('.tro-check'), {autoAlpha: 0, x: -10})
  gsap.set(sel('.tro-mark'), {scale: 0, transformOrigin: 'center'})
  gsap.set(sel('.tro-verdict'), {autoAlpha: 0, scale: 0.85})
  props.round.metrics.forEach((_, i) => {
    num[`b${i}`] = 0
    num[`a${i}`] = 0
  })
}

const play = () => {
  const sel = q()
  if (!sel) return
  tl?.kill()

  if (reduced()) {
    settle()
    gsap.set([sel('.tro-check'), sel('.tro-mark'), sel('.tro-verdict')], {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()
  tl.to(num, {
    ...Object.fromEntries(props.round.metrics.flatMap((m, i) => [[`b${i}`, m.before], [`a${i}`, m.after]])),
    duration: 0.8,
    ease: 'power1.out'
  })
    // the gate is walked one condition at a time, which is how it reads
    .to(sel('.tro-check'), {autoAlpha: 1, x: 0, duration: 0.28, stagger: 0.18, ease: 'power2.out'}, 0.25)
    .to(sel('.tro-mark'), {scale: 1, duration: 0.3, stagger: 0.18, ease: 'back.out(2.6)'}, '<')
    .to(sel('.tro-verdict'), {autoAlpha: 1, scale: 1, duration: 0.4, ease: 'back.out(1.8)'}, '>-0.05')

  // a small refusal, so a rejection registers as an event rather than a label
  if (!props.round.shipped) {
    tl.to(sel('.tro-verdict'), {x: -5, duration: 0.07, repeat: 5, yoyo: true, ease: 'none'}, '>-0.1')
      .set(sel('.tro-verdict'), {x: 0})
  }
}

usePlayInView(root, play, prime, 0.15)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <section ref="root" :class="['tro', round.shipped ? 'is-shipped' : 'is-held']">
    <header class="tro__head">
      <span class="tro__tag">{{ round.tag }}</span>
      <span class="tro__branch">{{ round.branch }}</span>
    </header>
    <h3 class="tro__title">{{ round.title }}</h3>
    <p class="tro__idea">{{ round.idea }}</p>

    <div class="tro__setup">
      <span v-for="s in round.setup" :key="s.k" class="tro__set">
        <em>{{ s.k }}</em><strong>{{ s.v }}</strong>
      </span>
    </div>

    <div class="tro__panels">
      <div class="tro__panel">
        <p class="tro__plabel">
          {{ copy.outcome }}
          <em>{{ round.compared }} · {{ round.scope }}</em>
        </p>
        <div class="tro__mhead">
          <span></span><span>{{ copy.before }}</span><span>{{ copy.after }}</span>
        </div>
        <div v-for="(m, i) in round.metrics" :key="m.label" class="tro__mrow">
          <span class="tro__mname">{{ m.label }}</span>
          <span class="tro__mval">{{ num[`b${i}`].toFixed(m.dp) }}</span>
          <span :class="['tro__mval', 'tro__mval--after', moved(m)]">{{ num[`a${i}`].toFixed(m.dp) }}</span>
        </div>
      </div>

      <div class="tro__panel tro__panel--gate">
        <p class="tro__plabel">
          {{ copy.gate }}
          <em>{{ copy.gateSub }}</em>
        </p>
        <ul class="tro__checks">
          <li v-for="c in round.checks" :key="c.label" class="tro-check">
            <span :class="['tro-mark', c.pass ? 'is-pass' : 'is-fail']" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <path v-if="c.pass" d="m5 12.5 4.5 4.5L19 7.5"/>
                <template v-else>
                  <path d="M7 7l10 10"/>
                  <path d="M17 7 7 17"/>
                </template>
              </svg>
            </span>
            <span class="tro__ctext">
              {{ c.label }}
              <em>{{ c.why }}</em>
            </span>
          </li>
        </ul>
        <p :class="['tro-verdict', 'tro__verdict', round.shipped ? 'is-shipped' : 'is-held']">
          {{ round.verdict }}
          <em>{{ round.verdictNote }}</em>
        </p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.tro {
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  background: var(--surface);
  padding: 1.15rem;
}

.tro.is-shipped {
  border-color: var(--accent-line);
}

.tro.is-held {
  border-color: var(--warn-line);
}

.tro__head {
  display: flex;
  align-items: baseline;
  gap: 0.6rem;
  flex-wrap: wrap;
}

.tro__tag {
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--accent-text);
}

.tro__branch {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.7rem;
  color: var(--ink-faint);
}

.tro__title {
  margin: 0.4rem 0 0.35rem;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--ink);
}

.tro__idea {
  margin: 0 0 0.9rem;
  font-size: 0.85rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.tro__setup {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin-bottom: 1rem;
}

.tro__set {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--border-soft);
  border-radius: 0.45rem;
  padding: 0.35rem 0.6rem;
  background: var(--surface-sunken);
}

.tro__set em {
  font-style: normal;
  font-size: 0.64rem;
  color: var(--ink-faint);
}

.tro__set strong {
  font-size: 0.82rem;
  color: var(--ink);
}

.tro__panels {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.9rem;
}

.tro__panel {
  border-radius: 0.6rem;
  background: var(--surface-sunken);
  padding: 0.85rem;
}

.tro__panel--gate {
  background: var(--accent-fill-soft);
}

.tro__plabel {
  margin: 0 0 0.65rem;
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--ink);
}

.tro__plabel em {
  display: block;
  font-style: normal;
  font-weight: 400;
  font-size: 0.68rem;
  color: var(--ink-faint);
}

.tro__mhead,
.tro__mrow {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 3.6rem 3.6rem;
  gap: 0.4rem;
  align-items: baseline;
}

.tro__mhead span {
  font-size: 0.64rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--accent-dim);
  text-align: right;
}

.tro__mrow + .tro__mrow,
.tro__mhead + .tro__mrow {
  margin-top: 0.35rem;
}

.tro__mname {
  font-size: 0.76rem;
  color: var(--ink-muted);
}

.tro__mval {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.78rem;
  color: var(--ink-faint);
}

.tro__mval--after {
  font-weight: 600;
  color: var(--ink-dim);
}

.tro__mval--after.is-good {
  color: var(--accent-text);
}

.tro__mval--after.is-bad {
  color: var(--warn-text);
}

.tro__checks {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.45rem;
}

.tro-check {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
}

.tro-mark {
  flex: 0 0 auto;
  width: 1.15rem;
  height: 1.15rem;
  border-radius: 999px;
  display: grid;
  place-items: center;
  margin-top: 0.1rem;
}

.tro-mark svg {
  width: 0.72rem;
  height: 0.72rem;
  fill: none;
  stroke-width: 2.6;
  stroke-linecap: round;
}

.tro-mark.is-pass {
  background: var(--accent-fill);
}

.tro-mark.is-pass svg {
  stroke: var(--accent-text);
}

.tro-mark.is-fail {
  background: var(--danger-fill);
}

.tro-mark.is-fail svg {
  stroke: var(--danger-text);
}

.tro__ctext {
  font-size: 0.78rem;
  color: var(--ink);
  line-height: 1.4;
}

.tro__ctext em {
  display: block;
  font-style: normal;
  font-size: 0.7rem;
  color: var(--ink-faint);
}

.tro__verdict {
  margin: 0.9rem 0 0;
  padding: 0.55rem 0.7rem;
  border-radius: 0.5rem;
  font-size: 0.84rem;
  font-weight: 700;
}

.tro__verdict em {
  display: block;
  font-style: normal;
  font-weight: 400;
  font-size: 0.72rem;
  margin-top: 0.15rem;
}

.tro__verdict.is-held {
  background: var(--warn-fill);
  color: var(--warn-text-strong);
}

.tro__verdict.is-shipped {
  background: var(--accent-fill);
  color: var(--accent-text-strong);
}

@media (max-width: 900px) {
  .tro__panels {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .tro {
    padding: 1rem;
  }

  .tro__mhead,
  .tro__mrow {
    grid-template-columns: minmax(0, 1fr) 3.1rem 3.1rem;
  }
}
</style>
