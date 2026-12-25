<script lang="ts" setup>
import {computed, onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * One line of the transcript, annotated. A bullet list of field names tells a
 * reader nothing about the shape of the thing; an actual line with its parts
 * called out does, and it fits the rest of the page, which prefers pictures.
 *
 * The two lines are invented, and the caption says so. The fields are not.
 */

const {tm} = useI18n()

type Part = { k: string; label: string; tone: 'speaker' | 'time' | 'conf' | 'flag' }

/** field names and export formats are the service's own, so they stay verbatim */
const copy = tm({
  en: {
    lineLead: 'One line, and everything attached to it',
    runLead: 'And the run reports on itself',
    exportLead: 'Four ways out',
    parts: [
      {k: 'speaker', label: 'who was talking', tone: 'speaker'},
      {k: 'start · end', label: 'where it sits on the timeline', tone: 'time'},
      {k: 'confidence', label: 'how clean the audio was', tone: 'conf'},
      {k: 'is_overlap', label: 'whether it came out of a collision', tone: 'flag'}
    ],
    exports: [
      {k: 'JSON', d: 'everything, for another program'},
      {k: 'SRT', d: 'straight into a subtitle track'},
      {k: 'VTT', d: 'the same, for the web'},
      {k: 'TXT', d: 'just the words, for a doc'}
    ],
    clean: 'clean',
    fromOverlap: 'from overlap',
    runClean: 'clean',
    runOverlap: 'overlapped',
    note: 'The two lines are made up — nothing from a real meeting appears here. The fields around them are the service\'s own: every segment carries its speaker, its span, a score, and whether it was recovered from a stretch where two people were talking at once. One warning about that score, because the name invites the wrong reading: it is measured from the waveform, not reported by the transcriber. It says the audio was clean, which is not the same as saying the words are right.'
  },
  th: {
    lineLead: 'หนึ่งบรรทัด กับทุกอย่างที่ติดมากับมัน',
    runLead: 'และตัวรันก็รายงานตัวเอง',
    exportLead: 'ออกได้สี่ทาง',
    parts: [
      {k: 'speaker', label: 'ใครเป็นคนพูด', tone: 'speaker'},
      {k: 'start · end', label: 'อยู่ตรงไหนบนเส้นเวลา', tone: 'time'},
      {k: 'confidence', label: 'เสียงชัดแค่ไหน', tone: 'conf'},
      {k: 'is_overlap', label: 'มาจากช่วงที่พูดชนกันหรือเปล่า', tone: 'flag'}
    ],
    exports: [
      {k: 'JSON', d: 'ครบทุกอย่าง สำหรับโปรแกรมอื่น'},
      {k: 'SRT', d: 'ยัดเข้า subtitle track ได้เลย'},
      {k: 'VTT', d: 'อันเดียวกัน แต่สำหรับเว็บ'},
      {k: 'TXT', d: 'เอาแค่คำ สำหรับเอกสาร'}
    ],
    clean: 'ชัด',
    fromOverlap: 'มาจากเสียงซ้อน',
    runClean: 'ชัด',
    runOverlap: 'ซ้อนกัน',
    note: 'สองบรรทัดนี้แต่งขึ้น ไม่มีอะไรจากการประชุมจริงอยู่ในนี้ แต่ field รอบๆ เป็นของจริงจากตัวบริการ: ทุก segment พก speaker, ช่วงเวลา, คะแนน และบอกว่าถูกกู้มาจากช่วงที่มีคนพูดพร้อมกันหรือเปล่า ขอเตือนเรื่องคะแนนนั้นหน่อย เพราะชื่อมันชวนให้อ่านผิด: มันวัดจากคลื่นเสียง ไม่ได้มาจากตัวถอดเสียง มันบอกว่าเสียงชัด ซึ่งไม่เหมือนกับบอกว่าคำถูก'
  }
})

const PARTS = computed(() => copy.value.parts as Part[])
const EXPORTS = computed(() => copy.value.exports)

const RUN = computed(() => [
  {k: copy.value.runClean, v: 78, tone: 'clean'},
  {k: copy.value.runOverlap, v: 22, tone: 'overlap'}
])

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
    <p class="tr__lead">{{ copy.lineLead }}</p>

    <div class="tr__lines">
      <div class="tr-row tr__line">
        <span class="tr__who tr__who--a">A</span>
        <span class="tr__span">00:04.2 → 00:09.8</span>
        <span class="tr__text">เรื่องงบประมาณไตรมาสหน้า ผมขอสรุปสั้น ๆ ก่อน</span>
        <span class="tr__conf">0.94</span>
        <span class="tr__flag tr__flag--clean">{{ copy.clean }}</span>
      </div>
      <div class="tr-row tr__line tr__line--overlap">
        <span class="tr__who tr__who--b">B</span>
        <span class="tr__span">00:09.1 → 00:11.6</span>
        <span class="tr__text">ขอโทษครับ ขอแทรกนิดนึง</span>
        <span class="tr__conf">0.71</span>
        <span class="tr__flag tr__flag--overlap">{{ copy.fromOverlap }}</span>
      </div>
    </div>

    <div class="tr__parts">
      <span v-for="p in PARTS" :key="p.k" :class="['tr-part', `is-${p.tone}`]">
        <code>{{ p.k }}</code>
        <em>{{ p.label }}</em>
      </span>
    </div>

    <p class="tr__lead tr__lead--gap">{{ copy.runLead }}</p>
    <div class="tr__run">
      <div v-for="r in RUN" :key="r.k" class="tr__run-row">
        <span class="tr__run-name">{{ r.k }}</span>
        <span class="tr__run-track">
          <i :class="['tr-seg', `is-${r.tone}`]" :style="{ width: r.v + '%' }"></i>
        </span>
        <span class="tr__run-val">{{ r.v }}%</span>
      </div>
    </div>

    <p class="tr__lead tr__lead--gap">{{ copy.exportLead }}</p>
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

    <figcaption class="tr__note">{{ copy.note }}</figcaption>
  </figure>
</template>

<style scoped>
.tr {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
  margin: 0;
}

.tr__lead {
  margin: 0 0 0.7rem;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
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
  background: var(--surface-sunken);
}

.tr__line--overlap {
  background: var(--warn-fill-soft);
}

.tr__who {
  width: 1.7rem;
  height: 1.7rem;
  border-radius: 999px;
  display: grid;
  place-items: center;
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--on-solid);
}

.tr__who--a {
  background: var(--accent-solid);
}

.tr__who--b {
  background: var(--info-solid);
}

.tr__span {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.72rem;
  color: var(--ink-faint);
}

.tr__text {
  font-size: 0.85rem;
  color: var(--ink);
}

.tr__conf {
  font-variant-numeric: tabular-nums;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--ink-dim);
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
  background: var(--border-soft);
  color: var(--ink-dim);
}

.tr__flag--overlap {
  background: var(--warn-line);
  color: var(--warn-text-strong);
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
  border: 1px solid var(--border-soft);
  border-radius: 0.5rem;
  padding: 0.4rem 0.65rem;
  background: var(--surface-sunken);
}

.tr-part code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--ink);
}

.tr-part em {
  font-style: normal;
  font-size: 0.68rem;
  color: var(--ink-faint);
}

.tr-part.is-speaker {
  border-color: var(--accent-fill);
}

.tr-part.is-flag {
  border-color: var(--warn-line);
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
  color: var(--ink-muted);
}

.tr__run-track {
  position: relative;
  height: 0.85rem;
  border-radius: 0.3rem;
  background: var(--surface-well);
  overflow: hidden;
}

.tr-seg {
  position: absolute;
  inset: 0 auto 0 0;
  border-radius: 0.3rem;
}

.tr-seg.is-clean {
  background: linear-gradient(90deg, var(--accent-solid-soft), var(--accent-solid));
}

.tr-seg.is-overlap {
  background: linear-gradient(90deg, var(--warn-solid-soft), var(--warn-solid));
}

.tr__run-val {
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-dim);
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
  border: 1px solid var(--border-soft);
  border-radius: 0.5rem;
  padding: 0.45rem 0.7rem;
  background: var(--surface-sunken);
}

.tr__chip-ico svg {
  width: 1.05rem;
  height: 1.05rem;
  fill: none;
  stroke: var(--accent-dim);
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.tr-chip strong {
  font-size: 0.8rem;
  color: var(--ink);
}

.tr-chip em {
  font-style: normal;
  font-size: 0.7rem;
  color: var(--ink-faint);
}

.tr__note {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-soft);
  font-size: 0.82rem;
  line-height: 1.65;
  color: var(--ink-muted);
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
