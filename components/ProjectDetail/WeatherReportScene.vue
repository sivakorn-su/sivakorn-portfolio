<script lang="ts" setup>
import MotionScene from '~/components/ProjectDetail/MotionScene.vue'
import type {SceneBuild} from '~/composables/useMotionScene'

/**
 * A reading leaves the monitoring station and ends up as advice on a phone.
 *
 * The source of the readings and the two report names come from the app's own
 * home screen, which is the picture at the top of the page. The levels are
 * deliberately unnumbered: the thresholds the app used are not recorded here,
 * and made-up ones would read as a standard.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'From a reading to advice',
    beats: [
      {label: 'The station measures', text: 'Readings come from the monitoring station at the BLCP power plant.'},
      {label: 'The server keeps them', text: 'They are held in MSSQL, and an ASP.NET MVC application turns them into reports.'},
      {label: 'A level becomes advice', text: 'A number on its own helps nobody. Each level comes with what to do about it.'},
      {label: 'It opens anywhere', text: 'The same report works on a phone, a laptop and a desktop, so employees can check it from wherever they live.'}
    ],
    note: 'Levels and advice are illustrative. The data source and the two report names are the ones in the app.',
    station: 'Monitoring station',
    app: 'ASP.NET MVC',
    tabs: ['PM2.5', 'General air quality'],
    advice: ['Fine to be outside', 'Sensitive groups, take it easy', 'Wear a mask, limit time outside'],
    devices: ['Phone', 'Laptop', 'Desktop']
  },
  th: {
    title: 'จากค่าที่วัดได้สู่คำแนะนำ',
    beats: [
      {label: 'สถานีตรวจวัด', text: 'ค่าที่ได้มาจากสถานีตรวจวัดของโรงไฟฟ้าบีแอลซีพี'},
      {label: 'เซิร์ฟเวอร์เก็บไว้', text: 'ข้อมูลเก็บใน MSSQL แล้วแอป ASP.NET MVC แปลงออกมาเป็นรายงาน'},
      {label: 'ระดับกลายเป็นคำแนะนำ', text: 'ตัวเลขลอยๆ ไม่ช่วยใคร แต่ละระดับจึงมาพร้อมกับสิ่งที่ควรทำ'},
      {label: 'เปิดที่ไหนก็ได้', text: 'รายงานเดียวกันใช้ได้ทั้งบนมือถือ โน้ตบุ๊ก และเดสก์ท็อป พนักงานเช็คได้จากที่ที่ตัวเองอยู่'}
    ],
    note: 'ระดับและคำแนะนำเป็นตัวอย่าง ส่วนแหล่งข้อมูลกับชื่อรายงานทั้งสองเป็นของจริงจากในแอป',
    station: 'สถานีตรวจวัด',
    app: 'ASP.NET MVC',
    tabs: ['ฝุ่น PM2.5', 'คุณภาพอากาศทั่วไป'],
    advice: ['ออกข้างนอกได้ตามปกติ', 'กลุ่มเสี่ยงควรลดกิจกรรม', 'ใส่หน้ากาก ลดเวลาอยู่ข้างนอก'],
    devices: ['มือถือ', 'โน้ตบุ๊ก', 'เดสก์ท็อป']
  }
})

/** where each particle starts; they are all drawn into the same inlet */
const DUST = [[12, 30], [30, 12], [22, 62], [128, 22], [140, 52], [118, 74], [48, 34], [104, 8], [8, 84], [146, 88]]
const INLET = [80, 40]

/** relative widths only, so that nothing here can be read as a measurement */
const ROWS = [62, 78, 54, 90]

const build: SceneBuild = ({tl, q, beat, pipe}) => {
  let t = beat(0)
  tl.from(q('.wr-mast'), {scaleY: 0, transformOrigin: '50% 100%', duration: 0.6}, t)
    .from(q('.wr-head'), {scale: 0, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(1.8)'}, t + 0.45)
    .fromTo(q('.wr-dust'), {autoAlpha: 0}, {autoAlpha: 1, duration: 0.4, stagger: 0.05}, t + 0.3)
    .to(q('.wr-dust'), {
      x: i => INLET[0] - DUST[i][0],
      y: i => INLET[1] - DUST[i][1],
      autoAlpha: 0, duration: 1.1, stagger: 0.12, ease: 'power2.in', immediateRender: false
    }, t + 1)
    .fromTo(q('.wr-pulse'), {scale: 0.6, autoAlpha: 0.7, transformOrigin: '50% 50%'}, {
      scale: 2.4, autoAlpha: 0, duration: 0.8, repeat: 1, immediateRender: false
    }, t + 1.8)

  t = beat(1)
  pipe(q('.wr-pipe--in'), t)
  tl.from(q('.wr-server'), {autoAlpha: 0.25, duration: 0.4}, t + 0.45)
    .from(q('.wr-row i'), {scaleX: 0, duration: 0.45, stagger: 0.16}, t + 0.7)
    .from(q('.wr-app'), {autoAlpha: 0, y: 10, duration: 0.45}, t + 1.7)

  t = beat(2)
  pipe(q('.wr-pipe--out'), t)
  tl.from(q('.wr-report'), {autoAlpha: 0, x: 24, duration: 0.5}, t + 0.45)
    .from(q('.wr-band'), {scaleX: 0, duration: 0.35, stagger: 0.12}, t + 0.8)
    .fromTo(q('.wr-gauge'), {'--n': 0.02}, {'--n': 0.17, duration: 0.6}, t + 1.1)
  // the needle climbs, and the advice changes with it
  const says = q('.wr-says')
  tl.fromTo(says[0], {autoAlpha: 0, y: 8}, {autoAlpha: 1, y: 0, duration: 0.3}, t + 1.2)
    .to(says[0], {autoAlpha: 0, y: -8, duration: 0.25}, t + 2.4)
    .to(q('.wr-gauge'), {'--n': 0.5, duration: 0.6, ease: 'power2.inOut'}, t + 2.4)
    .fromTo(says[1], {autoAlpha: 0, y: 8}, {autoAlpha: 1, y: 0, duration: 0.3}, t + 2.7)
    .to(says[1], {autoAlpha: 0, y: -8, duration: 0.25}, t + 3.9)
    .to(q('.wr-gauge'), {'--n': 0.83, duration: 0.6, ease: 'power2.inOut'}, t + 3.9)
    .from(says[2], {autoAlpha: 0, y: 8, duration: 0.3}, t + 4.2)

  t = beat(3)
  tl.from(q('.wr-device'), {autoAlpha: 0, y: 18, scale: 0.8, duration: 0.5, stagger: 0.2, ease: 'back.out(1.6)'}, t)
    .from(q('.wr-screen'), {scaleX: 0, duration: 0.35, stagger: 0.2}, t + 0.4)
}
</script>

<template>
  <MotionScene :beats="copy.beats" :build="build" :note="copy.note" :title="copy.title">
    <div class="wr">
      <div class="wr-station">
        <svg aria-hidden="true" viewBox="0 0 160 130">
          <g class="wr-mast">
            <path class="wr-line" d="M80 54V118M80 80 62 118M80 80 98 118M71 99h18"/>
            <path class="wr-line" d="M48 118h64"/>
          </g>
          <circle class="wr-pulse" cx="80" cy="40" r="14"/>
          <g class="wr-head">
            <rect class="wr-box" height="26" rx="5" width="36" x="62" y="28"/>
            <path class="wr-vent" d="M69 36h22M69 41h22M69 46h22"/>
          </g>
          <circle v-for="(d, i) in DUST" :key="i" :cx="d[0]" :cy="d[1]" :r="i % 3 ? 2.2 : 3.2" class="wr-dust"/>
        </svg>
        <p class="wr-name">{{ copy.station }}</p>
      </div>

      <span aria-hidden="true" class="ms-pipe wr-pipe--in"></span>

      <div class="wr-server">
        <p class="wr-name">MSSQL</p>
        <div aria-hidden="true" class="wr-rows">
          <span v-for="r in ROWS" :key="r" class="wr-row"><i :style="{ width: r + '%' }"></i></span>
        </div>
        <p class="wr-app">{{ copy.app }}</p>
      </div>

      <span aria-hidden="true" class="ms-pipe ms-pipe--turn wr-pipe--out"></span>

      <div class="wr-end">
        <div class="wr-report">
          <p class="wr-brand">SmartEnvi4U</p>
          <p class="wr-tabs"><span v-for="(name, i) in copy.tabs" :key="name" :class="!i && 'is-on'">{{ name }}</span></p>
          <div aria-hidden="true" class="wr-gauge">
            <span class="wr-band wr-band--ok"></span>
            <span class="wr-band wr-band--mid"></span>
            <span class="wr-band wr-band--bad"></span>
          </div>
          <p class="wr-advice"><span v-for="(a, i) in copy.advice" :key="a" :class="['wr-says', i < 2 && 'is-passing']">{{ a }}</span></p>
        </div>

        <ul class="wr-devices">
          <li v-for="(name, i) in copy.devices" :key="name" class="wr-device">
            <svg aria-hidden="true" viewBox="0 0 48 34">
              <template v-if="i === 0"><rect class="wr-shell" height="30" rx="3.5" width="17" x="15.5" y="2"/><path class="wr-screen" d="M20 10h8M20 15h8M20 20h5"/></template>
              <template v-else-if="i === 1"><rect class="wr-shell" height="21" rx="2" width="32" x="8" y="5"/><path class="wr-shell" d="M3 30h42"/><path class="wr-screen" d="M14 12h20M14 17h20M14 21h11"/></template>
              <template v-else><rect class="wr-shell" height="22" rx="2" width="40" x="4" y="2"/><path class="wr-shell" d="M24 24v7M16 31.5h16"/><path class="wr-screen" d="M10 9h28M10 14h28M10 19h15"/></template>
            </svg>
            {{ name }}
          </li>
        </ul>
      </div>
    </div>
  </MotionScene>
</template>

<style scoped>
.wr {
  display: grid;
  grid-template-columns: minmax(0, 9.5rem) minmax(1.5rem, 1fr) minmax(0, 9.5rem) minmax(1.5rem, 1fr) minmax(0, 17rem);
  gap: 0.75rem;
  align-items: center;
}

.wr-station svg {
  display: block;
  width: 100%;
  max-width: 10rem;
  margin-inline: auto;
  overflow: visible;
}

.wr-line,
.wr-vent,
.wr-shell,
.wr-screen {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.wr-line {
  stroke: var(--ink-faint);
  stroke-width: 2.5;
}

.wr-box {
  fill: var(--info-fill);
  stroke: var(--info-solid);
  stroke-width: 2;
}

.wr-vent {
  stroke: var(--info-text);
  stroke-width: 1.8;
}

.wr-dust {
  fill: var(--ink-dim);
  opacity: 0;
}

.wr-pulse {
  fill: none;
  stroke: var(--info-solid);
  stroke-width: 1.5;
  opacity: 0;
}

.wr-name {
  margin: 0;
  text-align: center;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ink-2);
}

.wr-server {
  border: 1px solid var(--border);
  border-radius: 0.6rem;
  background: var(--surface);
  padding: 0.75rem;
}

.wr-rows {
  display: grid;
  gap: 0.35rem;
  margin: 0.6rem 0 0.75rem;
}

.wr-row {
  display: block;
  height: 0.55rem;
  border-radius: 999px;
  background: var(--surface-well);
}

.wr-row i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--info-solid);
  transform-origin: left center;
}

.wr-app {
  margin: 0;
  border-radius: 0.35rem;
  padding: 0.3rem 0.4rem;
  background: var(--accent-fill);
  text-align: center;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--accent-text-strong);
}

.wr-report {
  border: 1px solid var(--border);
  border-radius: 0.6rem;
  background: var(--surface);
  padding: 0.85rem;
}

.wr-brand {
  margin: 0 0 0.55rem;
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--ink);
}

.wr-tabs {
  display: flex;
  gap: 0.35rem;
  margin: 0 0 1.35rem;
  font-size: 0.74rem;
}

.wr-tabs span {
  border: 1px solid var(--border);
  border-radius: 0.35rem;
  padding: 0.2rem 0.5rem;
  color: var(--ink-dim);
}

.wr-tabs .is-on {
  border-color: var(--info-solid);
  background: var(--info-fill);
  color: var(--info-text);
  font-weight: 600;
}

.wr-gauge {
  --n: 0.83;
  position: relative;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 3px;
}

/* the needle */
.wr-gauge::after {
  content: '';
  position: absolute;
  left: calc(var(--n) * 100%);
  top: -0.7rem;
  margin-left: -0.35rem;
  border: 0.35rem solid transparent;
  border-top: 0.5rem solid var(--ink);
  border-bottom: 0;
}

.wr-band {
  height: 0.6rem;
  transform-origin: left center;
}

.wr-band--ok {
  border-radius: 999px 0 0 999px;
  background: var(--ok-solid);
}

.wr-band--mid {
  background: var(--warn-solid);
}

.wr-band--bad {
  border-radius: 0 999px 999px 0;
  background: var(--danger-text);
}

/* all three share the cell; the timeline swaps them as the needle climbs */
.wr-advice {
  display: grid;
  margin: 0.7rem 0 0;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--ink);
}

.wr-says {
  grid-area: 1 / 1;
}

.wr-says.is-passing {
  opacity: 0;
}

.wr-devices {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
  margin: 0.85rem 0 0;
  padding: 0;
  list-style: none;
  text-align: center;
  font-size: 0.74rem;
  color: var(--ink-muted);
}

.wr-device svg {
  display: block;
  height: 2.4rem;
  margin: 0 auto 0.25rem;
}

.wr-shell {
  stroke: var(--ink-dim);
  stroke-width: 1.8;
}

.wr-screen {
  stroke: var(--info-solid);
  stroke-width: 2;
}

@media (max-width: 767px) {
  .wr {
    grid-template-columns: 7rem minmax(1rem, 1fr) 9.5rem;
    gap: 0.6rem;
  }

  .wr-pipe--in {
    min-width: 0;
  }

  .wr-pipe--out {
    grid-column: 3;
  }

  .wr-end {
    grid-column: 1 / -1;
  }
}
</style>
