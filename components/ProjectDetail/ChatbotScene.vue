<script lang="ts" setup>
import MotionScene from '~/components/ProjectDetail/MotionScene.vue'
import type {SceneBuild} from '~/composables/useMotionScene'

/**
 * The platform as its users meet it: several people at once, one of three kinds
 * of work each, and a credit balance that every one of them draws on.
 *
 * The panels further down cover retrieval and routing in detail. This is the
 * part they leave out, namely that answering is only one of the things it does.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'What the platform does with a request',
    beats: [
      {label: 'Many people ask at once', text: 'The platform was designed to hold up while a lot of people use it at the same time.'},
      {label: 'Credits come first', text: 'FastAPI checks and deducts credits before any work starts, on every action that costs something.'},
      {label: 'Three kinds of work', text: 'It answers from the company knowledge base, generates images, or calls a function to get something done.'},
      {label: 'Each result goes home', text: 'Every result comes back to the person who asked for it, in the same chat window.'}
    ],
    note: 'The requests, the function name and the credit amounts are illustrative.',
    asks: ['What does the leave policy say?', 'Draw a cover for the report', 'Open a ticket for this'],
    results: ['Answered', 'Image ready', 'Done'],
    credits: 'Credits',
    work: ['Knowledge base', 'Image generation', 'Function calling']
  },
  th: {
    title: 'แพลตฟอร์มทำอะไรกับหนึ่งคำขอ',
    beats: [
      {label: 'หลายคนถามพร้อมกัน', text: 'แพลตฟอร์มออกแบบมาให้ทนตอนที่คนจำนวนมากใช้งานในเวลาเดียวกัน'},
      {label: 'เครดิตมาก่อน', text: 'FastAPI ตรวจและหักเครดิตก่อนเริ่มงาน กับทุกการกระทำที่มีค่าใช้จ่าย'},
      {label: 'งานสามแบบ', text: 'ตอบจากคลังความรู้ของบริษัท สร้างภาพ หรือเรียก function เพื่อลงมือทำให้เสร็จ'},
      {label: 'ผลลัพธ์กลับไปหาเจ้าของ', text: 'ผลของแต่ละงานกลับไปหาคนที่ขอ ในหน้าต่างแชทเดิม'}
    ],
    note: 'คำขอ ชื่อ function และจำนวนเครดิตเป็นตัวอย่าง',
    asks: ['ระเบียบการลาว่ายังไง', 'วาดปกให้รายงานหน่อย', 'เปิด ticket เรื่องนี้ให้ที'],
    results: ['ตอบแล้ว', 'ได้ภาพแล้ว', 'เสร็จแล้ว'],
    credits: 'เครดิต',
    work: ['คลังความรู้', 'สร้างภาพ', 'Function calling']
  }
})

/** ten credits, of which the three requests spend the last four */
const CREDITS = 10
const SPENT = 4

/** a picture in 8 x 4 tiles: sky, a sun, and hills */
const PICTURE = ['sssssuus', 'sshssuus', 'shhhsshh', 'gggggggg'].join('').split('')

const build: SceneBuild = ({tl, q, beat, pipe}) => {
  let t = beat(0)
  tl.from(q('.cb-ask'), {autoAlpha: 0, x: -22, scale: 0.92, duration: 0.5, stagger: 0.12, ease: 'back.out(1.6)'}, t)
    .from(q('.cb-hub'), {autoAlpha: 0, scale: 0.9, duration: 0.5}, t + 0.6)
  // together, not one after another: that is the point of the beat
  pipe(q('.cb-in'), t + 1.1, {duration: 0.9})
  tl.fromTo(q('.cb-hub'), {'--ring': 0}, {'--ring': 1, duration: 0.3, yoyo: true, repeat: 1, immediateRender: false}, t + 1.95)

  t = beat(1)
  tl.from(q('.cb-credits'), {autoAlpha: 0, y: 10, duration: 0.4}, t)
    .from(q('.cb-coin'), {scale: 0, duration: 0.3, stagger: 0.04, ease: 'back.out(2)'}, t + 0.2)
    .fromTo(q('.cb-coin.is-spent i').reverse(), {scale: 1}, {scale: 0, duration: 0.3, stagger: 0.28, ease: 'power2.in'}, t + 1.2)

  t = beat(2)
  pipe(q('.cb-out'), t, {duration: 0.8})
  tl.from(q('.cb-work'), {autoAlpha: 0, x: 22, duration: 0.5, stagger: 0.12}, t + 0.6)
    .from(q('.cb-line'), {scaleX: 0, duration: 0.4, stagger: 0.12}, t + 1.2)
    .from(q('.cb-line.is-hit'), {backgroundColor: 'transparent', duration: 0.3, stagger: 0.15}, t + 1.8)
    .from(q('.cb-tile'), {autoAlpha: 0, scale: 0.4, duration: 0.3, stagger: {amount: 1.2, from: 'random'}}, t + 1.2)
    .from(q('.cb-code'), {clipPath: 'inset(0% 100% 0% 0%)', duration: 0.8, ease: 'steps(13)'}, t + 1.3)
    .from(q('.cb-ok'), {scale: 0, duration: 0.35, ease: 'back.out(2.2)'}, t + 2.2)

  t = beat(3)
  pipe(q('.cb-out'), t, {back: true})
  pipe(q('.cb-in'), t + 0.75, {back: true})
  tl.from(q('.cb-result'), {autoAlpha: 0, scale: 0.6, duration: 0.4, stagger: 0.12, ease: 'back.out(2)'}, t + 1.5)
}
</script>

<template>
  <MotionScene :beats="copy.beats" :build="build" :note="copy.note" :title="copy.title">
    <div class="cb">
      <template v-for="(ask, i) in copy.asks" :key="ask">
        <p :style="{ '--i': i + 1 }" class="cb-ask">
          {{ ask }}
          <span class="cb-result">{{ copy.results[i] }}</span>
        </p>
        <span :style="{ '--i': i + 1 }" aria-hidden="true" class="ms-pipe ms-pipe--turn cb-in"></span>
        <span :style="{ '--i': i + 1 }" aria-hidden="true" class="ms-pipe ms-pipe--turn cb-out"></span>
        <div :style="{ '--i': i + 1 }" class="cb-work">
          <p>{{ copy.work[i] }}</p>
          <div v-if="i === 0" aria-hidden="true" class="cb-lines">
            <i class="cb-line" style="width: 88%"></i>
            <i class="cb-line is-hit" style="width: 96%"></i>
            <i class="cb-line" style="width: 72%"></i>
          </div>
          <div v-else-if="i === 1" aria-hidden="true" class="cb-picture">
            <i v-for="(c, ti) in PICTURE" :key="ti" :class="['cb-tile', `is-${c}`]"></i>
          </div>
          <div v-else class="cb-call">
            <code class="cb-code">open_<wbr>ticket()</code>
            <svg aria-hidden="true" class="cb-ok" viewBox="0 0 12 12"><path d="M2.5 6.5 5 9l4.5-6"/></svg>
          </div>
        </div>
      </template>

      <div class="cb-hub">
        <strong>FastAPI</strong>
        <div class="cb-credits">
          <span>{{ copy.credits }}</span>
          <span aria-hidden="true" class="cb-coins">
            <b v-for="n in CREDITS" :key="n" :class="['cb-coin', n > CREDITS - SPENT && 'is-spent']"><i></i></b>
          </span>
        </div>
      </div>
    </div>
  </MotionScene>
</template>

<style scoped>
.cb {
  display: grid;
  grid-template-columns: minmax(0, 13rem) minmax(1.5rem, 1fr) minmax(0, 9.5rem) minmax(1.5rem, 1fr) minmax(0, 13rem);
  grid-template-rows: repeat(3, minmax(5.25rem, auto));
  gap: 0.85rem 0.6rem;
}

.cb-ask,
.cb-in,
.cb-out,
.cb-work {
  grid-row: var(--i);
}

.cb-ask {
  position: relative;
  grid-column: 1;
  align-self: center;
  margin: 0;
  border-radius: 0.8rem 0.8rem 0.2rem 0.8rem;
  padding: 0.65rem 0.85rem;
  background: var(--accent-fill);
  font-size: 0.86rem;
  line-height: 1.45;
  color: var(--ink);
}

.cb-result {
  position: absolute;
  right: 0.5rem;
  bottom: -0.75rem;
  border-radius: 999px;
  padding: 0.1rem 0.6rem;
  background: var(--ok-solid);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--on-solid);
}

.cb-in {
  grid-column: 2;
}

.cb-out {
  grid-column: 4;
}

.cb-hub {
  --ring: 0;
  grid-area: 1 / 3 / 4 / 4;
  display: grid;
  align-content: center;
  justify-items: center;
  gap: 1rem;
  border: 1px solid var(--border-strong);
  border-radius: 0.75rem;
  background: var(--surface);
  padding: 0.9rem 0.75rem;
  box-shadow: 0 0 0 calc(var(--ring) * 6px) rgb(var(--c-accent-solid) / 0.25);
}

.cb-hub strong {
  font-size: 1rem;
  font-weight: 600;
  color: var(--ink);
}

.cb-credits {
  display: grid;
  justify-items: center;
  gap: 0.45rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.cb-coins {
  display: grid;
  grid-template-columns: repeat(5, 1rem);
  gap: 0.35rem;
}

.cb-coin {
  height: 1rem;
  border: 1.5px solid var(--warn-solid);
  border-radius: 999px;
  padding: 1.5px;
}

.cb-coin i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--warn-solid);
}

.cb-coin.is-spent i {
  transform: scale(0);
}

.cb-work {
  grid-column: 5;
  display: grid;
  align-content: center;
  gap: 0.5rem;
  border: 1px solid var(--border);
  border-radius: 0.6rem;
  background: var(--surface);
  padding: 0.65rem 0.8rem;
}

.cb-work p {
  margin: 0;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-2);
}

.cb-lines {
  display: grid;
  gap: 0.3rem;
}

.cb-line {
  display: block;
  height: 0.45rem;
  border-radius: 999px;
  background: var(--border-strong);
  transform-origin: left center;
}

.cb-line.is-hit {
  background: var(--accent-solid);
}

.cb-picture {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  border-radius: 0.3rem;
  overflow: hidden;
}

.cb-tile {
  height: 10px;
}

.cb-tile.is-s { background: var(--info-solid-soft); }
.cb-tile.is-u { background: var(--warn-solid-soft); }
.cb-tile.is-h { background: var(--accent-solid); }
.cb-tile.is-g { background: var(--ok-solid); }

.cb-call {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.cb-code {
  border-radius: 0.3rem;
  padding: 0.2rem 0.45rem;
  background: var(--surface-well);
  font-size: 0.78rem;
  color: var(--ink);
  white-space: nowrap;
}

.cb-ok {
  flex: none;
  width: 1.1rem;
  height: 1.1rem;
  border-radius: 999px;
  padding: 0.15rem;
  background: var(--ok-solid);
  fill: none;
  stroke: var(--on-solid);
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* the same picture turned on its side: requests above, work below */
@media (max-width: 767px) {
  .cb {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    grid-template-rows: none;
    gap: 0.6rem 0.5rem;
  }

  .cb-ask,
  .cb-in,
  .cb-out,
  .cb-work {
    grid-column: var(--i);
  }

  .cb-ask {
    grid-row: 1;
    align-self: stretch;
    padding: 0.55rem 0.55rem 1rem;
    font-size: 0.78rem;
  }

  .cb-result {
    right: 0.25rem;
    padding-inline: 0.45rem;
  }

  .cb-in {
    grid-row: 2;
    margin-top: 0.5rem;
  }

  .cb-hub {
    grid-area: 3 / 1 / 4 / -1;
    gap: 0.6rem;
  }

  .cb-coins {
    grid-template-columns: repeat(10, 1rem);
  }

  .cb-out {
    grid-row: 4;
  }

  .cb-work {
    grid-row: 5;
    align-content: start;
    padding: 0.55rem;
  }

  .cb-work p {
    min-height: 2.4em;
    font-size: 0.74rem;
    line-height: 1.2;
  }

  .cb-call {
    display: grid;
    justify-items: center;
  }

  .cb-code {
    font-size: 0.74rem;
    white-space: normal;
  }
}
</style>
