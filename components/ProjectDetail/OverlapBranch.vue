<script lang="ts" setup>
import {computed, onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * What happens when two people talk at the same time, which is the part of this
 * system that is actually hard.
 *
 * A diarizer hands back who spoke when. Where two speakers overlap, one waveform
 * holds both voices, and handing that straight to an ASR model gets you one
 * garbled line attributed to whoever the diarizer guessed. So the timeline is
 * split in two: clean segments take the short path, overlapping ones are pulled
 * apart into separate streams first and each stream is matched back to a speaker
 * by voice before either reaches the transcriber.
 *
 * Shapes here are schematic. The segment times are made up; the route is not.
 */

const {tm} = useI18n()

/** model and package names stay verbatim; only what they do is translated */
const copy = tm({
  en: {
    clean: [
      {label: 'Whisper', note: 'faster-whisper large-v3'},
      {label: 'Text', note: 'with a confidence score'}
    ],
    overlap: [
      {label: 'ConvTasNet', note: 'Asteroid: one mix, two streams'},
      {label: 'WeSpeaker', note: 'match each stream to a speaker'},
      {label: 'Whisper', note: 'once per separated stream'},
      {label: 'Text', note: 'two lines, correctly attributed'}
    ],
    stages: ['Diarize', 'Split the timeline', 'Separate', 'Stitch back'],
    replay: '↻ Replay',
    handsBack: 'What the diarizer hands back',
    speakerA: 'Speaker A',
    speakerB: 'Speaker B',
    bothAtOnce: 'both at once',
    cleanRow: 'Clean segment',
    overlapRow: 'Overlapping segment',
    why: 'Handing a mixed waveform straight to a transcriber returns one garbled line credited to whichever speaker the diarizer picked. Splitting the timeline first costs an extra pass over a small fraction of the audio, and turns that line into two correct ones.',
    note: 'Segment times are illustrative. The route is the one the system takes.'
  },
  th: {
    clean: [
      {label: 'Whisper', note: 'faster-whisper large-v3'},
      {label: 'ข้อความ', note: 'พร้อมคะแนนความชัด'}
    ],
    overlap: [
      {label: 'ConvTasNet', note: 'Asteroid: เสียงผสมหนึ่ง แยกเป็นสองสาย'},
      {label: 'WeSpeaker', note: 'จับแต่ละสายกลับไปหาเจ้าของเสียง'},
      {label: 'Whisper', note: 'รันทีละสายที่แยกออกมา'},
      {label: 'ข้อความ', note: 'สองบรรทัด ระบุคนพูดถูกต้อง'}
    ],
    stages: ['แยกผู้พูด', 'ผ่าเส้นเวลา', 'แยกเสียง', 'เย็บกลับ'],
    replay: '↻ เล่นอีกครั้ง',
    handsBack: 'สิ่งที่ตัวแยกผู้พูดส่งกลับมา',
    speakerA: 'ผู้พูด A',
    speakerB: 'ผู้พูด B',
    bothAtOnce: 'พูดพร้อมกัน',
    cleanRow: 'ช่วงที่เสียงชัด',
    overlapRow: 'ช่วงที่เสียงซ้อน',
    why: 'ส่งคลื่นเสียงที่ปนกันเข้าตัวถอดเสียงตรงๆ จะได้บรรทัดเดียวที่มั่วๆ แล้วยกให้คนที่ตัวแยกผู้พูดเดาว่าใช่',
    note: 'เวลาของแต่ละช่วงเป็นตัวอย่าง แต่เส้นทางคือเส้นทางที่ระบบเดินจริง'
  }
})

const CLEAN = computed(() => copy.value.clean)
const OVERLAP = computed(() => copy.value.overlap)
const stageNames = computed(() => copy.value.stages)
const stage = ref(3)

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const parts = () => {
  const el = root.value
  if (!el) return null
  const q = gsap.utils.selector(el)
  return {
    el,
    segsA: q('.ob-seg--a'),
    segsB: q('.ob-seg--b'),
    zone: q('.ob-zone'),
    cleanRow: q('.ob-row--clean'),
    overlapRow: q('.ob-row--overlap'),
    steps: q('.ob-step'),
    arrows: q('.ob-arrow')
  }
}

const prime = () => {
  const p = parts()
  if (!p || reduced()) return
  stage.value = 0
  gsap.set([p.segsA, p.segsB], {scaleX: 0, transformOrigin: 'left center'})
  gsap.set(p.zone, {autoAlpha: 0, scaleY: 0.4, transformOrigin: 'center'})
  gsap.set([p.cleanRow, p.overlapRow], {autoAlpha: 0, y: 12})
  gsap.set([p.steps, p.arrows], {autoAlpha: 0, y: 8})
}

const play = () => {
  const p = parts()
  if (!p) return
  tl?.kill()

  if (reduced()) {
    stage.value = 3
    gsap.set([p.segsA, p.segsB, p.zone, p.cleanRow, p.overlapRow, p.steps, p.arrows], {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()

  // 1. the diarizer lays out who spoke when
  tl.call(() => (stage.value = 0))
      .to([p.segsA, p.segsB], {scaleX: 1, duration: 0.45, stagger: 0.08, ease: 'power2.out'})

  // 2. the stretch where two of them run at once is marked
  tl.call(() => (stage.value = 1))
      .to(p.zone, {autoAlpha: 1, scaleY: 1, duration: 0.4, ease: 'back.out(1.6)'}, '>-0.05')

  // 3. each kind of segment takes its own route
  tl.call(() => (stage.value = 2))
      .to(p.cleanRow, {autoAlpha: 1, y: 0, duration: 0.35}, '>-0.05')
      .to(p.overlapRow, {autoAlpha: 1, y: 0, duration: 0.35}, '<0.15')
      .to([...p.steps, ...p.arrows], {autoAlpha: 1, y: 0, duration: 0.3, stagger: 0.07}, '<0.1')

  tl.call(() => (stage.value = 3))
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <figure ref="root" class="ob">
    <div class="ob__bar">
      <div class="ob__stages">
        <span v-for="(name, i) in stageNames" :key="name" :class="['ob__stage', i <= stage && 'is-on']">
          {{ i + 1 }}. {{ name }}
        </span>
      </div>
      <button class="ob__replay" type="button" @click="play">{{ copy.replay }}</button>
    </div>

    <p class="ob__lead">{{ copy.handsBack }}</p>
    <div class="ob__timeline">
      <div class="ob__lane">
        <span class="ob__who">{{ copy.speakerA }}</span>
        <span class="ob__track">
          <i class="ob-seg ob-seg--a" style="left: 2%; width: 26%"></i>
          <i class="ob-seg ob-seg--a" style="left: 46%; width: 22%"></i>
        </span>
      </div>
      <div class="ob__lane">
        <span class="ob__who">{{ copy.speakerB }}</span>
        <span class="ob__track">
          <i class="ob-seg ob-seg--b" style="left: 32%; width: 30%"></i>
          <i class="ob-seg ob-seg--b" style="left: 74%; width: 22%"></i>
        </span>
      </div>
      <span class="ob-zone" style="left: 46%; width: 16%"><em>{{ copy.bothAtOnce }}</em></span>
    </div>

    <div class="ob__routes">
      <div class="ob__row ob-row--clean">
        <span class="ob__tag">{{ copy.cleanRow }}</span>
        <span class="ob__chain">
          <template v-for="(step, i) in CLEAN" :key="step.label">
            <span v-if="i" aria-hidden="true" class="ob-arrow">→</span>
            <span class="ob-step">
              <strong>{{ step.label }}</strong>
              <em>{{ step.note }}</em>
            </span>
          </template>
        </span>
      </div>

      <div class="ob__row ob-row--overlap">
        <span class="ob__tag ob__tag--warm">{{ copy.overlapRow }}</span>
        <span class="ob__chain">
          <template v-for="(step, i) in OVERLAP" :key="step.label">
            <span v-if="i" aria-hidden="true" class="ob-arrow">→</span>
            <span class="ob-step ob-step--warm">
              <strong>{{ step.label }}</strong>
              <em>{{ step.note }}</em>
            </span>
          </template>
        </span>
      </div>
    </div>

    <figcaption class="ob__note">
      {{ copy.why }}
      <span class="ob__fine">{{ copy.note }}</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.ob {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.ob__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.1rem;
  flex-wrap: wrap;
}

.ob__stages {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
}

.ob__stage {
  color: var(--ink-faint);
  transition: color 0.3s;
}

.ob__stage.is-on {
  color: var(--ink);
  font-weight: 600;
}

.ob__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.ob__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.ob__lead {
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
  margin: 0 0 0.6rem;
}

.ob__timeline {
  position: relative;
  display: grid;
  gap: 0.5rem;
  padding: 0.75rem 0 1.5rem;
}

.ob__lane {
  display: grid;
  grid-template-columns: 6rem 1fr;
  align-items: center;
  gap: 0.75rem;
}

.ob__who {
  font-size: 0.78rem;
  color: var(--ink-dim);
}

.ob__track {
  position: relative;
  height: 1.5rem;
  border-radius: 0.35rem;
  background: var(--surface-well);
}

.ob-seg {
  position: absolute;
  top: 0;
  bottom: 0;
  border-radius: 0.3rem;
}

.ob-seg--a {
  background: var(--accent-solid-soft);
}

.ob-seg--b {
  background: var(--accent-link);
}

/* the stretch the whole design exists for */
.ob-zone {
  position: absolute;
  top: 0.35rem;
  bottom: 0.6rem;
  margin-left: 6.75rem;
  border: 2px dashed var(--warn-solid);
  border-radius: 0.4rem;
  background: rgb(var(--c-warn-solid) / 0.08);
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.ob-zone em {
  font-style: normal;
  font-size: 0.68rem;
  font-weight: 600;
  color: var(--warn-text);
  background: var(--surface);
  padding: 0 0.35rem;
  transform: translateY(50%);
  white-space: nowrap;
}

.ob__routes {
  display: grid;
  gap: 0.9rem;
  margin-top: 0.5rem;
}

.ob__row {
  display: grid;
  grid-template-columns: 10rem 1fr;
  align-items: center;
  gap: 0.85rem;
}

.ob__tag {
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--accent-text);
}

.ob__tag--warm {
  color: var(--warn-text);
}

.ob__chain {
  display: flex;
  align-items: stretch;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.ob-step {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  border: 1px solid var(--accent-fill);
  background: var(--accent-fill-soft);
  border-radius: 0.5rem;
  padding: 0.4rem 0.6rem;
}

.ob-step--warm {
  border-color: var(--warn-line);
  background: var(--warn-fill-soft);
}

.ob-step strong {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ink);
}

.ob-step em {
  font-style: normal;
  font-size: 0.7rem;
  color: var(--ink-dim);
}

.ob-arrow {
  align-self: center;
  color: var(--accent-dim);
  font-size: 0.9rem;
}

.ob__note {
  margin-top: 1.1rem;
  font-size: 0.85rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.ob__fine {
  display: block;
  margin-top: 0.4rem;
  font-size: 0.8rem;
  color: var(--ink-faint);
}

@media (max-width: 767px) {
  .ob {
    padding: 1rem;
  }

  .ob__lane,
  .ob__row {
    grid-template-columns: 1fr;
    gap: 0.3rem;
  }

  .ob-zone {
    margin-left: 0;
  }
}
</style>
