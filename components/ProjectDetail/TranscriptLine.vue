<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * One line of the transcript, annotated. A bullet list of field names tells a
 * reader nothing about the shape of the thing; an actual line with its parts
 * called out does, and it fits the rest of the page, which prefers pictures.
 *
 * The two lines are invented, and the caption says so. The fields are not.
 */

type Part = { k: string; label: string; tone: 'speaker' | 'time' | 'conf' | 'flag' }

const PARTS: Part[] = [
  {k: 'speaker', label: 'who was talking', tone: 'speaker'},
  {k: 'start · end', label: 'where it sits on the timeline', tone: 'time'},
  {k: 'confidence', label: 'how clean the audio was', tone: 'conf'},
  {k: 'is_overlap', label: 'whether it came out of a collision', tone: 'flag'}
]

const EXPORTS = [
  {k: 'JSON', d: 'everything, for another program'},
  {k: 'SRT', d: 'straight into a subtitle track'},
  {k: 'VTT', d: 'the same, for the web'},
  {k: 'TXT', d: 'just the words, for a doc'}
]

const RUN = [
  {k: 'clean', v: 78, tone: 'clean'},
  {k: 'overlapped', v: 22, tone: 'overlap'}
]

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
const q = () => (root.value ? gsap.utils.selector(root.value) : null)

const prime = () => {
  const sel = q()
  if (!sel || reduced()) return
  gsap.set(sel('.tr-row'), {autoAlpha: 0, y: 10})
  gsap.set(sel('.tr-part'), {autoAlpha: 0, y: -6})
  gsap.set(sel('.tr-seg'), {scaleX: 0, transformOrigin: 'left center'})
  gsap.set(sel('.tr-chip'), {autoAlpha: 0, scale: 0.85})
}

const play = () => {
  const sel = q()
  if (!sel) return
  tl?.kill()

  if (reduced()) {
    gsap.set([sel('.tr-row'), sel('.tr-part'), sel('.tr-seg'), sel('.tr-chip')], {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()
  tl.to(sel('.tr-row'), {autoAlpha: 1, y: 0, duration: 0.4, stagger: 0.16, ease: 'power2.out'})
    .to(sel('.tr-part'), {autoAlpha: 1, y: 0, duration: 0.3, stagger: 0.08, ease: 'back.out(1.8)'}, '>-0.15')
    .to(sel('.tr-seg'), {scaleX: 1, duration: 0.7, stagger: 0.12, ease: 'power2.out'}, '>-0.1')
    .to(sel('.tr-chip'), {autoAlpha: 1, scale: 1, duration: 0.28, stagger: 0.06, ease: 'back.out(2)'}, '>-0.4')
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <figure ref="root" class="tr">
    <p class="tr__lead">One line, and everything attached to it</p>

    <div class="tr__lines">
      <div class="tr-row tr__line">
        <span class="tr__who tr__who--a">A</span>
        <span class="tr__span">00:04.2 → 00:09.8</span>
        <span class="tr__text">เรื่องงบประมาณไตรมาสหน้า ผมขอสรุปสั้น ๆ ก่อน</span>
        <span class="tr__conf">0.94</span>
        <span class="tr__flag tr__flag--clean">clean</span>
      </div>
      <div class="tr-row tr__line tr__line--overlap">
        <span class="tr__who tr__who--b">B</span>
        <span class="tr__span">00:09.1 → 00:11.6</span>
        <span class="tr__text">ขอโทษครับ ขอแทรกนิดนึง</span>
        <span class="tr__conf">0.71</span>
        <span class="tr__flag tr__flag--overlap">from overlap</span>
      </div>
    </div>

    <div class="tr__parts">
      <span v-for="p in PARTS" :key="p.k" :class="['tr-part', `is-${p.tone}`]">
        <code>{{ p.k }}</code>
        <em>{{ p.label }}</em>
      </span>
    </div>

    <p class="tr__lead tr__lead--gap">And the run reports on itself</p>
    <div class="tr__run">
      <div v-for="r in RUN" :key="r.k" class="tr__run-row">
        <span class="tr__run-name">{{ r.k }}</span>
        <span class="tr__run-track">
          <i :class="['tr-seg', `is-${r.tone}`]" :style="{ width: r.v + '%' }"></i>
        </span>
        <span class="tr__run-val">{{ r.v }}%</span>
      </div>
    </div>

    <p class="tr__lead tr__lead--gap">Four ways out</p>
    <div class="tr__chips">
      <span v-for="e in EXPORTS" :key="e.k" class="tr-chip">
        <span aria-hidden="true" class="tr__chip-ico">
          <svg viewBox="0 0 24 24">
            <path d="M5.5 3.5h9l4.5 4.5v12.5h-13z"/>
            <path d="M14.5 3.5V8H19"/>
          </svg>
        </span>
        <strong>{{ e.k }}</strong>
        <em>{{ e.d }}</em>
      </span>
    </div>

    <figcaption class="tr__note">
      The two lines are made up — nothing from a real meeting appears here. The fields around them are the
      service's own: every segment carries its speaker, its span, a score, and whether it was recovered from a
      stretch where two people were talking at once. One warning about that score, because the name invites
      the wrong reading: it is measured from the waveform, not reported by the transcriber. It says the audio
      was clean, which is not the same as saying the words are right.
    </figcaption>
  </figure>
</template>

<style scoped>
.tr {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem;
  margin: 0;
}

.tr__lead {
  margin: 0 0 0.7rem;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #9ca3af;
  font-weight: 600;
}

.tr__lead--gap {
  margin-top: 1.6rem;
}

.tr__lines {
  display: grid;
  gap: 0.5rem;
}

.tr__line {
  display: grid;
  grid-template-columns: 1.7rem 7.5rem minmax(0, 1fr) 3rem 6.5rem;
  align-items: center;
  gap: 0.6rem;
  padding: 0.6rem 0.7rem;
  border-radius: 0.55rem;
  background: #fbfbfd;
}

.tr__line--overlap {
  background: #fffbeb;
}

.tr__who {
  width: 1.7rem;
  height: 1.7rem;
  border-radius: 999px;
  display: grid;
  place-items: center;
  font-size: 0.78rem;
  font-weight: 700;
  color: #fff;
}

.tr__who--a {
  background: #8b5cf6;
}

.tr__who--b {
  background: #0ea5e9;
}

.tr__span {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.72rem;
  color: #9ca3af;
}

.tr__text {
  font-size: 0.85rem;
  color: #111827;
}

.tr__conf {
  font-variant-numeric: tabular-nums;
  font-size: 0.78rem;
  font-weight: 600;
  color: #6b7280;
  text-align: right;
}

.tr__flag {
  font-size: 0.68rem;
  font-weight: 600;
  text-align: center;
  border-radius: 999px;
  padding: 0.15rem 0.5rem;
}

.tr__flag--clean {
  background: #f3f4f6;
  color: #6b7280;
}

.tr__flag--overlap {
  background: #fde68a;
  color: #92400e;
}

.tr__parts {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.9rem;
}

.tr-part {
  display: flex;
  flex-direction: column;
  gap: 0.05rem;
  border: 1px solid #f1f1f6;
  border-radius: 0.5rem;
  padding: 0.4rem 0.65rem;
  background: #fcfcfe;
}

.tr-part code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.74rem;
  font-weight: 600;
  color: #111827;
}

.tr-part em {
  font-style: normal;
  font-size: 0.68rem;
  color: #9ca3af;
}

.tr-part.is-speaker {
  border-color: #ede9fe;
}

.tr-part.is-flag {
  border-color: #fde68a;
}

.tr__run {
  display: grid;
  gap: 0.55rem;
}

.tr__run-row {
  display: grid;
  grid-template-columns: 6.5rem 1fr 3rem;
  align-items: center;
  gap: 0.7rem;
}

.tr__run-name {
  font-size: 0.8rem;
  color: #4b5563;
}

.tr__run-track {
  position: relative;
  height: 0.85rem;
  border-radius: 0.3rem;
  background: #f6f6fa;
  overflow: hidden;
}

.tr-seg {
  position: absolute;
  inset: 0 auto 0 0;
  border-radius: 0.3rem;
}

.tr-seg.is-clean {
  background: linear-gradient(90deg, #ddd6fe, #a78bfa);
}

.tr-seg.is-overlap {
  background: linear-gradient(90deg, #fcd34d, #f59e0b);
}

.tr__run-val {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.8rem;
  font-weight: 600;
  color: #6b7280;
}

.tr__chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.tr-chip {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  border: 1px solid #f1f1f6;
  border-radius: 0.5rem;
  padding: 0.45rem 0.7rem;
  background: #fcfcfe;
}

.tr__chip-ico svg {
  width: 1.05rem;
  height: 1.05rem;
  fill: none;
  stroke: #c4b5fd;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.tr-chip strong {
  font-size: 0.8rem;
  color: #111827;
}

.tr-chip em {
  font-style: normal;
  font-size: 0.7rem;
  color: #9ca3af;
}

.tr__note {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: 1px solid #f3f4f6;
  font-size: 0.82rem;
  line-height: 1.65;
  color: #4b5563;
}

@media (max-width: 760px) {
  .tr {
    padding: 1rem;
  }

  .tr__line {
    grid-template-columns: 1.7rem minmax(0, 1fr);
    grid-template-areas:
      'who span'
      'text text'
      'conf flag';
    row-gap: 0.35rem;
  }

  .tr__who { grid-area: who; }
  .tr__span { grid-area: span; }
  .tr__text { grid-area: text; }
  .tr__conf { grid-area: conf; text-align: left; }
  .tr__flag { grid-area: flag; justify-self: start; }

  .tr__run-row {
    grid-template-columns: 5.5rem 1fr 2.6rem;
  }
}
</style>
