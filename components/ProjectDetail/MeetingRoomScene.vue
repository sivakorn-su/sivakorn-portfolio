<script lang="ts" setup>
import gsap from 'gsap'
import MotionScene from '~/components/ProjectDetail/MotionScene.vue'
import type {SceneBuild} from '~/composables/useMotionScene'

/**
 * One booking, one clash, and the calendar both sides read.
 *
 * The form fields and room names are the ones in the page's own screenshots.
 * The times are made up. Nothing here claims the system suggests a free room:
 * the second person picks another one themselves.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'How a room gets booked',
    beats: [
      {label: 'Fill in the form', text: 'A user picks a room, how many people are coming, and when it starts and ends.'},
      {label: 'The booking takes its slot', text: 'PHP writes it to MSSQL, and that hour in that room is taken.'},
      {label: 'A clash does not get in', text: 'Someone else wants the same room over the same time. That request is turned away, so they pick another room.'},
      {label: 'Everyone reads one calendar', text: 'Users see what is free. Admins manage people, bookings and equipment from the same data.'}
    ],
    note: 'Times are illustrative. The form fields and room names are the ones in the app.',
    form: 'Booking Meeting Room',
    room: 'Meeting room', people: 'People', start: 'Start', end: 'End', submit: 'Submit',
    taken: 'Already booked',
    booked: 'Booked',
    user: 'User', userDoes: 'Views the calendar, books rooms, reserves equipment',
    admin: 'Admin', adminDoes: 'Manages users, bookings and equipment'
  },
  th: {
    title: 'ห้องหนึ่งห้องถูกจองยังไง',
    beats: [
      {label: 'กรอกฟอร์ม', text: 'ผู้ใช้เลือกห้อง ใส่จำนวนคน แล้วระบุเวลาเริ่มกับเวลาจบ'},
      {label: 'การจองได้ช่องของมัน', text: 'PHP เขียนลง MSSQL แล้วชั่วโมงนั้นของห้องนั้นก็ไม่ว่างอีกต่อไป'},
      {label: 'จองชนกันเข้าไม่ได้', text: 'อีกคนอยากได้ห้องเดียวกันในเวลาที่ทับกัน คำขอนั้นถูกปฏิเสธ เขาเลยเลือกห้องอื่นแทน'},
      {label: 'ทุกคนดูปฏิทินเดียวกัน', text: 'ผู้ใช้เห็นว่าช่วงไหนว่าง ส่วนแอดมินจัดการคน การจอง และอุปกรณ์จากข้อมูลชุดเดียวกัน'}
    ],
    note: 'เวลาเป็นตัวอย่าง ส่วนช่องในฟอร์มกับชื่อห้องเป็นของจริงจากในแอป',
    form: 'จองห้องประชุม',
    room: 'ห้องประชุม', people: 'จำนวนคน', start: 'เริ่ม', end: 'จบ', submit: 'ส่ง',
    taken: 'มีคนจองแล้ว',
    booked: 'จองแล้ว',
    user: 'ผู้ใช้', userDoes: 'ดูปฏิทิน จองห้อง จองอุปกรณ์',
    admin: 'แอดมิน', adminDoes: 'จัดการผู้ใช้ การจอง และอุปกรณ์'
  }
})

const HOURS = ['09', '10', '11', '12', '13']

const build: SceneBuild = ({tl, q, beat}) => {
  const submit = q('.mr-submit')[0] as HTMLElement

  /** how far a block is from the submit button, so it can be thrown from there */
  const fromSubmit = (el: Element) => {
    const s = submit.getBoundingClientRect()
    const r = el.getBoundingClientRect()
    return {
      x: s.left + s.width / 2 - (r.left + r.width / 2),
      y: s.top + s.height / 2 - (r.top + r.height / 2),
      scale: 0.5,
      autoAlpha: 0
    }
  }
  const press = (at: number) => {
    tl.fromTo(submit, {scale: 1}, {scale: 0.92, duration: 0.1, yoyo: true, repeat: 1, ease: 'power1.inOut'}, at)
  }

  const [first] = q('.mr-first')
  const [clash] = q('.mr-clash')
  const [second] = q('.mr-second')

  // the form ends on the second person's booking; the first one's values are
  // what the earlier beats show, laid over the same fields
  gsap.set(q('.mr-now'), {autoAlpha: 0})

  let t = beat(0)
  tl.from(q('.mr-form'), {y: 24, autoAlpha: 0, duration: 0.6}, t)
    .fromTo(q('.mr-was'), {autoAlpha: 0, y: 8}, {autoAlpha: 1, y: 0, duration: 0.35, stagger: 0.35}, t + 0.6)
    .from(q('.mr-cal'), {autoAlpha: 0, y: 24, duration: 0.6}, t + 0.25)
  press(t + 2.5)

  t = beat(1)
  tl.from(first, {...fromSubmit(first), duration: 0.8, ease: 'power3.inOut'}, t)
    .from(q('.mr-first .mr-tick'), {scale: 0, duration: 0.35, ease: 'back.out(2)'}, t + 0.8)

  t = beat(2)
  // the next person asks for the same room, half an hour into the first booking
  tl.to(q('.mr-was--room, .mr-was--people, .mr-was--start, .mr-was--end'), {autoAlpha: 0, duration: 0.2}, t)
    .to(q('.mr-now--people, .mr-now--start, .mr-now--end'), {autoAlpha: 1, duration: 0.25}, t + 0.2)
    .to(q('.mr-ask'), {autoAlpha: 1, duration: 0.25}, t + 0.2)
  press(t + 0.7)
  tl.fromTo(clash, fromSubmit(clash), {
    x: 0, y: 0, scale: 1, autoAlpha: 1, duration: 0.6, ease: 'power3.in', immediateRender: false
  }, t + 0.85)
    .to(clash, {keyframes: {x: [0, -9, 8, -6, 4, 0]}, duration: 0.45, ease: 'none'}, t + 1.45)
    .to(first, {keyframes: {scale: [1, 1.06, 1]}, duration: 0.35, ease: 'none'}, t + 1.45)
    .fromTo(q('.mr-no'), {autoAlpha: 0, y: 6}, {autoAlpha: 1, y: 0, duration: 0.25, immediateRender: false}, t + 1.5)
    .to([clash, ...q('.mr-no')], {autoAlpha: 0, y: 14, duration: 0.35, ease: 'power2.in'}, t + 2.9)
    // another room, same time
    .to(q('.mr-ask'), {autoAlpha: 0, duration: 0.2}, t + 3.1)
    .to(q('.mr-now--room'), {autoAlpha: 1, duration: 0.3}, t + 3.3)
  press(t + 3.8)
  tl.from(second, {...fromSubmit(second), duration: 0.7, ease: 'power3.inOut'}, t + 3.95)
    .from(q('.mr-second .mr-tick'), {scale: 0, duration: 0.35, ease: 'back.out(2)'}, t + 4.65)

  t = beat(3)
  tl.from(q('.mr-view'), {opacity: 0.3, duration: 0.5, stagger: 0.25}, t)
    .fromTo(q('.mr-view'), {scale: 1}, {
      scale: 1.02, duration: 0.25, yoyo: true, repeat: 1, stagger: 0.25, ease: 'power1.inOut', immediateRender: false
    }, t)
    .fromTo(q('.mr-block:not(.mr-clash)'), {scale: 1}, {
      scale: 1.05, duration: 0.25, yoyo: true, repeat: 1, stagger: 0.1, ease: 'power1.inOut', immediateRender: false
    }, t + 0.7)
}
</script>

<template>
  <MotionScene :beats="copy.beats" :build="build" :note="copy.note" :title="copy.title">
    <div class="mr">
      <div class="mr-form">
        <p class="mr-form__title">{{ copy.form }}</p>
        <div class="mr-field mr-field--wide">
          <span>{{ copy.room }}</span>
          <b><i class="mr-was mr-was--room">Radeon</i><i class="mr-ask">Radeon</i><i class="mr-now mr-now--room">Geforce01</i></b>
        </div>
        <div class="mr-field">
          <span>{{ copy.people }}</span>
          <b><i class="mr-was mr-was--people">15</i><i class="mr-now mr-now--people">6</i></b>
        </div>
        <div class="mr-field">
          <span>{{ copy.start }}</span>
          <b><i class="mr-was mr-was--start">10:00</i><i class="mr-now mr-now--start">10:30</i></b>
        </div>
        <div class="mr-field">
          <span>{{ copy.end }}</span>
          <b><i class="mr-was mr-was--end">11:00</i><i class="mr-now mr-now--end">11:30</i></b>
        </div>
        <span class="mr-submit">{{ copy.submit }}</span>
      </div>

      <div class="mr-cal">
        <div aria-hidden="true" class="mr-hours">
          <span v-for="h in HOURS" :key="h">{{ h }}:00</span>
        </div>

        <div class="mr-row">
          <span class="mr-room">Radeon</span>
          <div class="mr-track">
            <span class="mr-block mr-first" style="left: 20%; width: 20%">
              <svg aria-hidden="true" class="mr-tick" viewBox="0 0 12 12"><path d="M2.5 6.5 5 9l4.5-6"/></svg>
              <em>{{ copy.booked }}</em>
            </span>
            <span aria-hidden="true" class="mr-block mr-clash" style="left: 30%; width: 20%"></span>
            <span aria-hidden="true" class="mr-no">{{ copy.taken }}</span>
          </div>
        </div>

        <div class="mr-row">
          <span class="mr-room">Geforce01</span>
          <div class="mr-track">
            <span class="mr-block mr-second" style="left: 30%; width: 20%">
              <svg aria-hidden="true" class="mr-tick" viewBox="0 0 12 12"><path d="M2.5 6.5 5 9l4.5-6"/></svg>
              <em>{{ copy.booked }}</em>
            </span>
            <span class="mr-block mr-block--other" style="left: 65%; width: 25%"></span>
          </div>
        </div>

        <div class="mr-row">
          <span class="mr-room">Geforce02</span>
          <div class="mr-track">
            <span class="mr-block mr-block--other" style="left: 0; width: 28%"></span>
          </div>
        </div>
      </div>

      <div class="mr-views">
        <p class="mr-view"><strong>{{ copy.user }}</strong>{{ copy.userDoes }}</p>
        <p class="mr-view"><strong>{{ copy.admin }}</strong>{{ copy.adminDoes }}</p>
      </div>
    </div>
  </MotionScene>
</template>

<style scoped>
.mr {
  display: grid;
  grid-template-columns: minmax(0, 15rem) minmax(0, 1fr);
  gap: 1.25rem 2rem;
  align-items: start;
}

.mr-form {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.65rem 0.5rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.6rem;
  padding: 0.9rem;
}

.mr-form__title,
.mr-field--wide,
.mr-submit {
  grid-column: 1 / -1;
}

.mr-form__title {
  margin: 0;
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--ink);
}

.mr-field span {
  display: block;
  margin-bottom: 0.2rem;
  font-size: 0.72rem;
  color: var(--ink-dim);
}

/* both people's answers share the cell, and the timeline swaps them */
.mr-field b {
  display: grid;
  align-items: center;
  height: 2rem;
  padding-inline: 0.55rem;
  border: 1px solid var(--border-strong);
  border-radius: 0.35rem;
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--ink);
}

.mr-field i {
  grid-area: 1 / 1;
  font-style: normal;
}

.mr-was,
.mr-ask {
  opacity: 0;
}

.mr-submit {
  justify-self: end;
  border-radius: 0.35rem;
  padding: 0.35rem 0.9rem;
  background: var(--accent-link);
  color: var(--ink-inverse);
  font-size: 0.8rem;
  font-weight: 600;
}

.mr-cal {
  display: grid;
  gap: 0.5rem;
}

.mr-hours,
.mr-row {
  display: grid;
}

.mr-hours {
  grid-template-columns: repeat(5, 1fr);
  margin-left: 5.5rem;
  font-size: 0.72rem;
  color: var(--ink-dim);
  font-variant-numeric: tabular-nums;
}

.mr-row {
  grid-template-columns: 5rem minmax(0, 1fr);
  gap: 0.5rem;
  align-items: center;
}

.mr-room {
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--ink-2);
}

.mr-track {
  position: relative;
  height: 3rem;
  border-radius: 0.4rem;
  /* an hour line every fifth of the way across */
  background:
    repeating-linear-gradient(90deg, var(--border) 0 1px, transparent 1px 20%),
    var(--surface-well);
}

.mr-block {
  position: absolute;
  inset-block: 0.3rem;
  display: grid;
  place-content: center;
  justify-items: center;
  border-radius: 0.35rem;
  background: var(--accent-link);
  color: var(--ink-inverse);
}

.mr-block--other {
  background: var(--accent-dim);
}

.mr-block em {
  font-size: 0.72rem;
  font-style: normal;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
}

.mr-tick {
  width: 0.85rem;
  height: 0.85rem;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.mr-clash {
  opacity: 0;
  background: rgb(var(--c-danger-text) / 0.22);
  border: 2px solid var(--danger-text);
}

.mr-no {
  position: absolute;
  left: 53%;
  top: 50%;
  margin-top: -0.75rem;
  opacity: 0;
  border-radius: 0.3rem;
  padding: 0.15rem 0.5rem;
  background: var(--danger-fill);
  color: var(--danger-text);
  font-size: 0.76rem;
  font-weight: 600;
  line-height: 1.2rem;
  white-space: nowrap;
}

.mr-views {
  grid-column: 1 / -1;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}

.mr-view {
  margin: 0;
  border: 1px solid var(--accent-line);
  border-radius: 0.5rem;
  padding: 0.6rem 0.8rem;
  background: var(--accent-fill-soft);
  font-size: 0.8rem;
  line-height: 1.5;
  color: var(--ink-muted);
}

.mr-view strong {
  display: block;
  font-weight: 600;
  color: var(--accent-text);
}

@media (max-width: 767px) {
  .mr {
    grid-template-columns: minmax(0, 1fr);
  }

  .mr-form__title {
    grid-column: 1 / 3;
    align-self: center;
  }

  .mr-submit {
    grid-area: 1 / 3;
  }

  .mr-hours {
    margin-left: 4.25rem;
    font-size: 0.68rem;
  }

  .mr-row {
    grid-template-columns: 4rem minmax(0, 1fr);
    gap: 0.25rem;
  }

  .mr-room {
    font-size: 0.72rem;
  }

  .mr-track {
    height: 2.25rem;
  }

  .mr-block em {
    font-size: 0.66rem;
  }

  .mr-block .mr-tick {
    display: none;
  }
}
</style>
