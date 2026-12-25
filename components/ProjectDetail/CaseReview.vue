<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {createTimeline, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * What a raised case turns into: its evidence folder fills in, then a person
 * reviews it, approves it, copies the report text, and later records what
 * came of it. The outcome row is the number the proof of concept exists for.
 */

const files = [
  {name: 'snapshot.jpg', note: 'annotated frame'},
  {name: 'vehicle.jpg', note: 'crop of the vehicle'},
  {name: 'plate.jpg', note: 'crop of the plate area'},
  {name: 'clip.mp4', note: 'H.264, seconds around it'},
  {name: 'case.json', note: 'rule, time, GPS'}
]

const outcomes = ['Reported', 'Waiting', 'Paid out']

const root = ref<HTMLElement | null>(null)
let tl: ReturnType<typeof createTimeline> | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    rows: [...el.querySelectorAll<HTMLElement>('.cr-file')],
    review: el.querySelector<HTMLElement>('.cr-review')!,
    approve: el.querySelector<HTMLElement>('.cr-approve')!,
    toast: el.querySelector<HTMLElement>('.cr-toast')!,
    pills: [...el.querySelectorAll<HTMLElement>('.cr-pill')]
  }
}

const prime = () => {
  const p = parts()
  if (!p || reduced()) return
  utils.set([...p.rows, p.review, p.toast], {opacity: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  tl?.revert()

  if (reduced()) {
    utils.set([...p.rows, p.review], {opacity: 1})
    p.pills.forEach(pl => pl.classList.add('cr-pill--on'))
    return
  }

  tl = createTimeline({loop: true, loopDelay: 1600})
  tl.call(() => {
    p.approve.classList.remove('cr-approve--on')
    p.pills.forEach(pl => pl.classList.remove('cr-pill--on'))
  }, 0)
  tl.set([...p.rows, p.review, p.toast], {opacity: 0})
  tl.add(p.rows, {
    opacity: [0, 1],
    translateX: [-18, 0],
    duration: 380,
    delay: (_: unknown, i: number) => i * 260,
    ease: 'out(3)'
  }, 100)
  tl.add(p.review, {opacity: [0, 1], translateY: [14, 0], duration: 450, ease: 'out(3)'}, 1700)
  tl.add(p.approve, {scale: [1, 0.92, 1], duration: 320, ease: 'inOut(2)'}, 2900)
  tl.call(() => p.approve.classList.add('cr-approve--on'), 3050)
  tl.add(p.toast, {opacity: [0, 1, 1, 0], translateY: [6, 0, 0, 0], duration: 1600}, 3300)
  p.pills.forEach((pl, i) => tl!.call(() => pl.classList.add('cr-pill--on'), 4300 + i * 700))
  tl.add([...p.rows, p.review], {opacity: 0, duration: 400}, 7400)
}

usePlayInView(root, play, prime)
onBeforeUnmount(() => tl?.revert())
</script>

<template>
  <figure ref="root" class="cr">
    <div class="cr__bar">
      <h3 class="cr__title">From a raised case to a known outcome</h3>
      <button class="cr__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <div class="cr__grid">
      <div class="cr-folder">
        <p class="cr-folder__name">out/cases/case_031/</p>
        <div v-for="f in files" :key="f.name" class="cr-file">
          <span class="cr-file__check">✓</span>
          <span class="cr-file__name">{{ f.name }}</span>
          <span class="cr-file__note">{{ f.note }}</span>
        </div>
      </div>

      <div class="cr-review">
        <p class="cr-review__head">Review · missing plate · car #12</p>
        <div class="cr-review__shot" aria-hidden="true">
          <span>snapshot</span>
        </div>
        <div class="cr-review__actions">
          <span class="cr-approve">Approve</span>
          <span class="cr-reject">Not a case</span>
        </div>
        <p class="cr-toast">Report text copied — the person sends it in their own name</p>
        <div class="cr-outcome">
          <span class="cr-outcome__label">Outcome</span>
          <span v-for="o in outcomes" :key="o" class="cr-pill">{{ o }}</span>
        </div>
      </div>
    </div>

    <figcaption class="cr__caption">
      Every case stops at a person. The outcome row exports to CSV, because the question this proof of concept
      has to answer is how many reviewed reports actually lead to action.
    </figcaption>
  </figure>
</template>

<style scoped>
.cr {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.cr__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.cr__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ink);
}

.cr__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.cr__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.cr__grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1rem;
  min-height: 16rem;
}

@media (min-width: 768px) {
  .cr__grid { grid-template-columns: 1fr 1fr; }
}

.cr-folder {
  background: var(--surface-sunken);
  border-radius: 0.5rem;
  padding: 1rem;
}

.cr-folder__name {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--accent-text-strong);
  margin-bottom: 0.6rem;
}

.cr-file {
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
  padding: 0.35rem 0;
  border-top: 1px solid var(--border);
}

.cr-file__check { color: var(--ok-text); font-weight: 700; font-size: 0.8rem; }
.cr-file__name { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.82rem; color: var(--ink); }
.cr-file__note { font-size: 0.75rem; color: var(--ink-dim); margin-left: auto; text-align: right; }

.cr-review {
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  padding: 1rem;
}

.cr-review__head {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 0.6rem;
}

.cr-review__shot {
  height: 5rem;
  border-radius: 0.4rem;
  background: linear-gradient(135deg, #374151, #1f2937);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-size: 0.75rem;
  margin-bottom: 0.7rem;
}

.cr-review__actions {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.cr-approve, .cr-reject {
  display: inline-block;
  font-size: 0.78rem;
  font-weight: 600;
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  border: 1px solid var(--border-strong);
  color: var(--ink-2);
  transition: background 0.2s, color 0.2s, border-color 0.2s;
}

.cr-approve--on {
  background: #16a34a;
  border-color: #16a34a;
  color: #fff;
}

.cr-toast {
  font-size: 0.75rem;
  color: var(--info-text);
  background: var(--info-fill);
  border-radius: 0.4rem;
  padding: 0.3rem 0.5rem;
  margin-bottom: 0.6rem;
  opacity: 0;
}

.cr-outcome {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.cr-outcome__label {
  font-size: 0.75rem;
  color: var(--ink-dim);
  margin-right: 0.2rem;
}

.cr-pill {
  font-size: 0.72rem;
  font-weight: 600;
  border-radius: 999px;
  padding: 0.15rem 0.6rem;
  background: var(--border-soft);
  color: var(--ink-faint);
  transition: background 0.3s, color 0.3s;
}

.cr-pill--on {
  background: var(--accent-fill);
  color: var(--accent-text);
}

.cr__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}
</style>
