<script lang="ts" setup>
import {computed,onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * Where a request goes after retrieval has finished with it, and what the
 * self-hosted half of the pool does that a hosted endpoint cannot.
 *
 * The last four steps are the point of the panel. A retrieval prompt is mostly
 * passages; prefix caching only helps while the prompt starts identically, which
 * retrieval rarely arranges; LMCache reuses cached blocks wherever they sit and
 * keeps them outside the engine entirely.
 *
 * Sourced from the LMCache docs and repository rather than from memory:
 * CacheBlend for non-prefix reuse, a tiered store across CPU memory, local disk
 * and remote backends, and a standalone daemon so caches outlive the engine.
 */

const W = 976
const H = 310

const A = {x: 8, y: 121, w: 210, h: 88}
const B = {x: 290, y: 121, w: 210, h: 88}
const C1 = {x: 600, y: 22, w: 360, h: 76}
const C2 = {x: 600, y: 128, w: 360, h: 76}
const D = {x: 600, y: 224, w: 360, h: 76}

const midY = A.y + A.h / 2

const {tm} = useI18n()

/**
 * Product names (LiteLLM, vLLM, OpenRouter, LMCache, CacheBlend, FastAPI,
 * OpenWebUI) and the prompt-part labels are identical in both branches: they name
 * real components and real pieces of a real prompt.
 */
const copy = tm({
  en: {
    steps: [
      {title: 'Credits are checked before anything runs', body: "A request arriving from the OpenWebUI front end hits FastAPI first, where the caller's remaining credits are checked and deducted. Doing it here rather than afterwards means a request that cannot be paid for never reaches a model at all."},
      {title: 'One API in front of every model', body: 'LiteLLM presents a single OpenAI-compatible surface to everything upstream. Which model serves a request becomes a routing decision rather than a change in the code that called it.'},
      {title: 'Hosted for breadth, self-hosted for the rest', body: 'OpenRouter covers the long tail of hosted models without a separate integration each time. Traffic that should stay in-house goes to a self-hosted vLLM instead.'},
      {title: 'A retrieval prompt is mostly passages', body: 'System instructions and the passages retrieval returned are the bulk of every request. The question itself is a short tail on the end, and all of it has to be processed before the first token of an answer appears.'},
      {title: 'Prefix caching stops at the first difference', body: 'A prefix cache can only reuse a prompt that starts identically. Retrieval rarely obliges: ask something else and different passages come back, in a different order, so everything from the first changed token onwards is computed again, even the passages already seen.'},
      {title: 'LMCache reuses a block wherever it sits', body: 'CacheBlend lifts reuse past the prefix, matching cached KV blocks at any position in the prompt and recomputing only the tokens needed to keep the answer coherent. A passage processed yesterday in second place is still a cache hit today in third.'},
      {title: 'And it keeps those caches outside the engine', body: 'LMCache runs as its own layer with a tiered store behind it, spilling from GPU and CPU memory out to local disk and remote backends. Caches outlive the request that built them, survive the engine restarting, and are shared between serving instances. Long-context, multi-turn and retrieval workloads are exactly what it is built for.'}
    ],
    rowNames: ['First question', 'New question, prefix caching alone', 'The same question, with LMCache'],
    rowNotes: ['nothing to reuse yet', 'retrieval returned C then A, so reuse ends at the system prompt', 'passage A is a hit in its new position'],
    tiers: ['GPU and CPU memory', 'Local disk', 'Remote backends'],
    quota: 'Quota check',
    quotaSub: 'FastAPI · credits',
    oneApi: 'one API surface',
    hosted: 'hosted models',
    selfHosted: 'self-hosted',
    lmcacheSub: 'non-prefix KV reuse · tiered store',
    barsTitle: 'What vLLM has to compute, per request',
    legendCompute: 'computed now',
    legendGpu: 'prefix cache hit',
    legendLm: 'LMCache hit',
    tiersTitle: 'Where LMCache keeps them',
    note: "Bar lengths are illustrative. LMCache's own comparison demo, two vLLM instances sharing a cached document through a local SSD, reports its engine running almost six times faster than stock vLLM on that workload — their measurement on their hardware, not a figure from this platform."
  },
  th: {
    steps: [
      {title: 'เครดิตถูกตรวจก่อนอะไรจะเริ่มรัน', body: 'คำขอที่มาจากหน้าบ้าน OpenWebUI ชน FastAPI ก่อน ตรงนั้นเครดิตที่เหลือของผู้เรียกจะถูกตรวจและหัก ทำตรงนี้แทนที่จะทำทีหลังแปลว่าคำขอที่จ่ายไม่ไหวจะไปไม่ถึงโมเดลเลย'},
      {title: 'API เดียวอยู่หน้าโมเดลทุกตัว', body: 'LiteLLM ยื่นหน้าตาแบบ OpenAI-compatible เดียวให้ทุกอย่างที่อยู่ฝั่งบน เรื่องว่าโมเดลไหนจะรับคำขอจึงกลายเป็นการตัดสินใจเรื่อง routing แทนที่จะเป็นการแก้โค้ดที่เรียกมัน'},
      {title: 'hosted ไว้กว้าง รันเองไว้ที่เหลือ', body: 'OpenRouter ครอบหางยาวของโมเดลแบบ hosted โดยไม่ต้องต่อ integration ใหม่ทุกครั้ง ส่วน traffic ที่ควรอยู่ในบ้านก็ไปที่ vLLM ที่รันเองแทน'},
      {title: 'prompt แบบ retrieval ส่วนใหญ่คือย่อหน้า', body: 'คำสั่งระบบกับย่อหน้าที่ retrieval คืนมาคือเนื้อหลักของทุกคำขอ ตัวคำถามเองเป็นหางสั้นๆ ท้ายสุด และทั้งหมดนั้นต้องถูกประมวลผลก่อนที่ token แรกของคำตอบจะโผล่'},
      {title: 'prefix caching หยุดที่จุดต่างจุดแรก', body: 'prefix cache ใช้ซ้ำได้เฉพาะ prompt ที่ขึ้นต้นเหมือนกันเป๊ะ ซึ่ง retrieval แทบไม่เคยให้: ถามอย่างอื่นก็ได้ย่อหน้าคนละชุด เรียงคนละลำดับ ทุกอย่างตั้งแต่ token แรกที่ต่างไปจึงถูกคำนวณใหม่ทั้งหมด แม้แต่ย่อหน้าที่เคยเห็นแล้ว'},
      {title: 'LMCache ใช้ block ซ้ำได้ไม่ว่ามันอยู่ตรงไหน', body: 'CacheBlend ยกการใช้ซ้ำให้พ้นข้อจำกัดเรื่อง prefix ด้วยการจับคู่ KV block ที่ cache ไว้ที่ตำแหน่งไหนก็ได้ใน prompt แล้วคำนวณใหม่เฉพาะ token ที่จำเป็นต่อความต่อเนื่องของคำตอบ ย่อหน้าที่ประมวลผลไปเมื่อวานในลำดับที่สอง วันนี้อยู่ลำดับที่สามก็ยังเป็น cache hit'},
      {title: 'และมันเก็บ cache เหล่านั้นไว้นอกตัว engine', body: 'LMCache รันเป็นชั้นของตัวเองโดยมี store แบบหลายชั้นอยู่ข้างหลัง ล้นจากหน่วยความจำ GPU และ CPU ออกไปที่ดิสก์และ backend ระยะไกล cache อยู่ได้นานกว่าคำขอที่สร้างมัน รอดจากการ restart engine และแชร์กันได้ระหว่าง instance ที่เสิร์ฟอยู่ งานแบบ long-context, multi-turn และ retrieval คือสิ่งที่มันถูกสร้างมาเพื่อพอดี'}
    ],
    rowNames: ['คำถามแรก', 'คำถามใหม่ ใช้แค่ prefix caching', 'คำถามเดียวกัน แต่มี LMCache'],
    rowNotes: ['ยังไม่มีอะไรให้ใช้ซ้ำ', 'retrieval คืน C มาก่อน A การใช้ซ้ำจึงจบที่ system prompt', 'passage A เป็น hit ในตำแหน่งใหม่ของมัน'],
    tiers: ['หน่วยความจำ GPU และ CPU', 'ดิสก์ในเครื่อง', 'backend ระยะไกล'],
    quota: 'ตรวจโควตา',
    quotaSub: 'FastAPI · เครดิต',
    oneApi: 'หน้าตา API เดียว',
    hosted: 'โมเดลแบบ hosted',
    selfHosted: 'รันเอง',
    lmcacheSub: 'ใช้ KV ซ้ำโดยไม่ต้องเป็น prefix · store หลายชั้น',
    barsTitle: 'สิ่งที่ vLLM ต้องคำนวณ ต่อหนึ่งคำขอ',
    legendCompute: 'คำนวณตอนนี้',
    legendGpu: 'prefix cache hit',
    legendLm: 'LMCache hit',
    tiersTitle: 'LMCache เก็บมันไว้ที่ไหน',
    note: 'ความยาวแท่งเป็นภาพประกอบ ส่วน demo เปรียบเทียบของ LMCache เอง ที่ให้ vLLM สองตัวแชร์เอกสารที่ cache ไว้ผ่าน SSD ในเครื่อง รายงานว่า engine ของมันเร็วกว่า vLLM เปล่าๆ เกือบหกเท่าบนงานนั้น — เป็นการวัดของเขาบนเครื่องของเขา ไม่ใช่ตัวเลขจากแพลตฟอร์มนี้'
  }
})

const steps = computed(() => copy.value.steps)
const LAST = steps.value.length - 1

/**
 * The three prompts, as bar rows. Segment labels name real parts of a real
 * prompt, so they stay in English; only the row's name and its note describe
 * what is happening and are translated.
 */
const ROW_SHAPE = [
  {
    key: 'first',
    segs: [
      {label: 'system prompt', w: 22, state: 'compute'},
      {label: 'passage A', w: 29, state: 'compute'},
      {label: 'passage B', w: 29, state: 'compute'},
      {label: 'question', w: 20, state: 'ask'}
    ]
  },
  {
    key: 'prefix',
    segs: [
      {label: 'system prompt', w: 22, state: 'gpu'},
      {label: 'passage C', w: 29, state: 'compute'},
      {label: 'passage A', w: 29, state: 'compute'},
      {label: 'question', w: 20, state: 'ask'}
    ]
  },
  {
    key: 'lmcache',
    segs: [
      {label: 'system prompt', w: 22, state: 'gpu'},
      {label: 'passage C', w: 29, state: 'compute'},
      {label: 'passage A', w: 29, state: 'lm'},
      {label: 'question', w: 20, state: 'ask'}
    ]
  }
]

const promptRows = computed(() => ROW_SHAPE.map((r, i) => ({
  ...r,
  name: copy.value.rowNames[i],
  note: copy.value.rowNotes[i]
})))

const tiers = computed(() => copy.value.tiers)

const root = ref<HTMLElement | null>(null)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

/** dash the full length of a path so a tween can draw it back in */
const prepareDraw = (el: SVGPathElement) => {
  const len = el.getTotalLength()
  gsap.set(el, {strokeDasharray: len, strokeDashoffset: len})
}

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)

  // same deferral as SystemFlow: ScrollSmoother does not exist during a child's
  // own onMounted, and pinType is chosen when the trigger is built
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return

    mm = gsap.matchMedia()

    mm.add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
      el.classList.add('is-scrubbed')

      const q = gsap.utils.selector(el)
      const glows = gsap.utils.toArray<SVGElement>('.mr-node__glow', el)
      const panels = gsap.utils.toArray<HTMLElement>('.mr__panel', el)
      const links = gsap.utils.toArray<SVGPathElement>('.mr__link', el)

      links.forEach(prepareDraw)
      gsap.set(panels.slice(1), {autoAlpha: 0, y: 14})
      gsap.set(glows.slice(1), {opacity: 0})
      gsap.set(q('.mr__kv'), {autoAlpha: 0, y: 14})
      gsap.set(q('.mr__kv-row'), {autoAlpha: 0})
      gsap.set(q('.mr__kv-fill'), {scaleX: 0, transformOrigin: 'left center'})
      gsap.set(q('.mr__tiers'), {autoAlpha: 0})

      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: el,
          start: 'center center',
          end: `+=${LAST * 24}%`,
          pin: true,
          pinType: 'transform',
          scrub: 0.6,
          invalidateOnRefresh: true
        }
      })

      const swap = (i: number, at: number) => {
        tl.to(panels[i - 1], {autoAlpha: 0, y: -14, duration: 0.35}, at)
          .to(panels[i], {autoAlpha: 1, y: 0, duration: 0.35}, at + 0.3)
      }

      /** a row appears, then its computed segments fill left to right */
      const drawRow = (key: string, at: number) => {
        tl.to(q(`.mr__kv-row--${key}`), {autoAlpha: 1, duration: 0.3}, at)
          .to(q(`.mr__kv-row--${key} .mr__kv-fill`), {
            scaleX: 1,
            ease: 'none',
            duration: 0.32,
            stagger: 0.16
          }, at + 0.15)
      }

      // 1 → 2: the straight run into the router
      tl.to(links[0], {strokeDashoffset: 0, ease: 'none', duration: 1}, 0)
        .to(glows[1], {opacity: 1, duration: 0.3}, 0.7)
      swap(1, 0.6)

      // 2 → 3: the fork out of it
      tl.to([links[1], links[2]], {strokeDashoffset: 0, ease: 'none', duration: 1}, 1)
        .to([glows[2], glows[3]], {opacity: 1, duration: 0.3, stagger: 0.1}, 1.6)
      swap(2, 1.6)

      // 3 → 4: attention moves to the self-hosted side, and one prompt is opened up
      tl.to(q('.mr-node--hosted'), {opacity: 0.3, duration: 0.4}, 2.4)
        .to(q('.mr__kv'), {autoAlpha: 1, y: 0, duration: 0.4}, 2.4)
      drawRow('first', 2.5)
      swap(3, 2.6)

      // 4 → 5: the same prompt again, and how little a prefix cache can save
      drawRow('prefix', 3.5)
      swap(4, 3.6)

      // 5 → 6: LMCache joins, and the moved passage is a hit after all
      tl.to(links[3], {strokeDashoffset: 0, ease: 'none', duration: 0.5}, 4.4)
        .to(glows[4], {opacity: 1, duration: 0.3}, 4.7)
      drawRow('lmcache', 4.6)
      swap(5, 4.6)

      // 6 → 7: where those caches actually live
      tl.to(q('.mr__tiers'), {autoAlpha: 1, duration: 0.3}, 5.5)
        .from(q('.mr__tier'), {y: 10, autoAlpha: 0, duration: 0.3, stagger: 0.12}, 5.6)
      swap(6, 5.6)

      setTimeout(() => ScrollTrigger.refresh(), 0)

      return () => el.classList.remove('is-scrubbed')
    })
  }, 0)
})

onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
  mm?.revert()
  mm = null
})
</script>

<template>
  <figure ref="root" class="mr">
    <div class="mr__rail">
      <svg
          :viewBox="`0 0 ${W} ${H}`"
          aria-label="A request passes a credit check in FastAPI, then a LiteLLM router, which sends it either to OpenRouter or to a self-hosted vLLM, whose KV cache is extended by LMCache"
          class="mr__svg"
          role="img"
      >
        <path :d="`M${A.x + A.w} ${midY} L${B.x} ${midY}`" class="mr__link"/>
        <path
            :d="`M${B.x + B.w} ${midY} C${B.x + B.w + 56} ${midY}, ${C1.x - 56} ${C1.y + C1.h / 2}, ${C1.x} ${C1.y + C1.h / 2}`"
            class="mr__link"
        />
        <path
            :d="`M${B.x + B.w} ${midY} C${B.x + B.w + 56} ${midY}, ${C2.x - 56} ${C2.y + C2.h / 2}, ${C2.x} ${C2.y + C2.h / 2}`"
            class="mr__link"
        />
        <path :d="`M${C2.x + C2.w / 2} ${C2.y + C2.h} L${D.x + D.w / 2} ${D.y}`" class="mr__link mr__link--down"/>

        <g class="mr-node">
          <rect :height="A.h" :width="A.w" :x="A.x" :y="A.y" class="mr-node__box" rx="12"/>
          <rect :height="A.h" :width="A.w" :x="A.x" :y="A.y" class="mr-node__glow" rx="12"/>
          <text :x="A.x + A.w / 2" :y="A.y + 38" class="mr-node__label" text-anchor="middle">{{ copy.quota }}</text>
          <text :x="A.x + A.w / 2" :y="A.y + 60" class="mr-node__sub" text-anchor="middle">{{ copy.quotaSub }}</text>
        </g>

        <g class="mr-node">
          <rect :height="B.h" :width="B.w" :x="B.x" :y="B.y" class="mr-node__box" rx="12"/>
          <rect :height="B.h" :width="B.w" :x="B.x" :y="B.y" class="mr-node__glow" rx="12"/>
          <text :x="B.x + B.w / 2" :y="B.y + 38" class="mr-node__label" text-anchor="middle">LiteLLM</text>
          <text :x="B.x + B.w / 2" :y="B.y + 60" class="mr-node__sub" text-anchor="middle">{{ copy.oneApi }}</text>
        </g>

        <g class="mr-node mr-node--hosted">
          <rect :height="C1.h" :width="C1.w" :x="C1.x" :y="C1.y" class="mr-node__box" rx="12"/>
          <rect :height="C1.h" :width="C1.w" :x="C1.x" :y="C1.y" class="mr-node__glow" rx="12"/>
          <text :x="C1.x + C1.w / 2" :y="C1.y + 32" class="mr-node__label" text-anchor="middle">OpenRouter</text>
          <text :x="C1.x + C1.w / 2" :y="C1.y + 54" class="mr-node__sub" text-anchor="middle">{{ copy.hosted }}</text>
        </g>

        <g class="mr-node mr-node--inhouse">
          <rect :height="C2.h" :width="C2.w" :x="C2.x" :y="C2.y" class="mr-node__box" rx="12"/>
          <rect :height="C2.h" :width="C2.w" :x="C2.x" :y="C2.y" class="mr-node__glow" rx="12"/>
          <text :x="C2.x + C2.w / 2" :y="C2.y + 32" class="mr-node__label" text-anchor="middle">vLLM</text>
          <text :x="C2.x + C2.w / 2" :y="C2.y + 54" class="mr-node__sub" text-anchor="middle">{{ copy.selfHosted }}</text>
        </g>

        <g class="mr-node mr-node--lmcache">
          <rect :height="D.h" :width="D.w" :x="D.x" :y="D.y" class="mr-node__box" rx="12"/>
          <rect :height="D.h" :width="D.w" :x="D.x" :y="D.y" class="mr-node__glow" rx="12"/>
          <text :x="D.x + D.w / 2" :y="D.y + 32" class="mr-node__label" text-anchor="middle">LMCache</text>
          <text :x="D.x + D.w / 2" :y="D.y + 54" class="mr-node__sub" text-anchor="middle">{{ copy.lmcacheSub }}
          </text>
        </g>
      </svg>
    </div>

    <div class="mr__panels">
      <p v-for="step in steps" :key="step.title" class="mr__panel">
        <strong class="mr__panel-title">{{ step.title }}</strong>
        <span>{{ step.body }}</span>
      </p>
    </div>

    <div class="mr__kv">
      <div class="mr__kv-head">
        <p class="mr__kv-lead">{{ copy.barsTitle }}</p>
        <p class="mr__legend">
          <span class="mr__legend-item"><i class="mr__sw mr__sw--compute"></i>{{ copy.legendCompute }}</span>
          <span class="mr__legend-item"><i class="mr__sw mr__sw--gpu"></i>{{ copy.legendGpu }}</span>
          <span class="mr__legend-item"><i class="mr__sw mr__sw--lm"></i>{{ copy.legendLm }}</span>
        </p>
      </div>

      <div v-for="row in promptRows" :key="row.key" :class="['mr__kv-row', `mr__kv-row--${row.key}`]">
        <span class="mr__kv-name">
          {{ row.name }}
          <em class="mr__kv-note">{{ row.note }}</em>
        </span>
        <span class="mr__kv-bar">
          <span
              v-for="seg in row.segs"
              :key="seg.label"
              :class="['mr__kv-seg', `is-${seg.state}`]"
              :style="{ flex: `0 0 ${seg.w}%` }"
          >
            <span v-if="seg.state === 'compute' || seg.state === 'ask'" class="mr__kv-fill"></span>
            <em>{{ seg.label }}</em>
          </span>
        </span>
      </div>

      <div class="mr__tiers">
        <p class="mr__kv-lead">{{ copy.tiersTitle }}</p>
        <div class="mr__tier-list">
          <span v-for="tier in tiers" :key="tier" class="mr__tier">{{ tier }}</span>
        </div>
      </div>
    </div>

    <figcaption class="mr__note">{{ copy.note }}</figcaption>
  </figure>
</template>

<style scoped>
.mr {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.mr__svg {
  width: 100%;
  height: auto;
  display: block;
}

.mr__link {
  fill: none;
  stroke: var(--accent-dim);
  stroke-width: 2.5;
  stroke-linecap: round;
}

.mr__link--down {
  stroke: var(--info-dim);
}

.mr-node__box {
  fill: var(--on-solid);
  stroke: var(--border);
  stroke-width: 1.5;
}

.mr-node__glow {
  fill: var(--accent-fill-soft);
  stroke: var(--accent-link);
  stroke-width: 1.8;
}

.mr-node--lmcache .mr-node__glow {
  fill: var(--info-fill-soft);
  stroke: var(--info-text);
}

.mr-node__label {
  fill: var(--ink);
  font-size: 18px;
  font-weight: 600;
}

.mr-node__sub {
  fill: var(--ink-dim);
  font-size: 13px;
}

.mr__panels {
  position: relative;
  margin-top: 1.1rem;
}

.mr.is-scrubbed .mr__panels {
  min-height: 8.5rem;
}

.mr__panel {
  display: block;
  font-size: 0.9rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.mr__panel + .mr__panel {
  margin-top: 0.85rem;
}

.mr.is-scrubbed .mr__panel {
  position: absolute;
  inset: 0;
}

.mr.is-scrubbed .mr__panel + .mr__panel {
  margin-top: 0;
}

.mr__panel-title {
  display: block;
  color: var(--ink);
  font-weight: 600;
  margin-bottom: 0.2rem;
}

/* one prompt drawn to proportion, three times over */
.mr__kv {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-soft);
}

.mr__kv-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}

.mr__kv-lead {
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-faint);
  margin: 0 0 0.7rem;
}

.mr__legend {
  display: flex;
  gap: 0.9rem;
  flex-wrap: wrap;
  margin: 0 0 0.7rem;
  font-size: 0.74rem;
  color: var(--ink-dim);
}

.mr__legend-item {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}

.mr__sw {
  width: 0.85rem;
  height: 0.85rem;
  border-radius: 0.2rem;
  display: inline-block;
}

.mr__sw--compute {
  background: var(--accent-line);
}

.mr__sw--gpu {
  background: repeating-linear-gradient(-45deg, var(--accent-fill-soft), var(--accent-fill-soft) 4px, var(--accent-solid-soft) 4px, var(--accent-solid-soft) 8px);
  border: 1px dashed var(--accent-dim);
}

.mr__sw--lm {
  background: repeating-linear-gradient(-45deg, var(--info-fill-soft), var(--info-fill-soft) 4px, var(--info-solid-soft) 4px, var(--info-solid-soft) 8px);
  border: 1px dashed var(--info-dim);
}

.mr__kv-row {
  display: grid;
  grid-template-columns: 15rem 1fr;
  align-items: center;
  gap: 1rem;
}

.mr__kv-row + .mr__kv-row {
  margin-top: 0.7rem;
}

.mr__kv-name {
  font-size: 0.82rem;
  color: var(--ink-2);
}

.mr__kv-note {
  display: block;
  font-style: normal;
  font-size: 0.74rem;
  color: var(--ink-faint);
  line-height: 1.4;
  margin-top: 0.1rem;
}

.mr__kv-bar {
  display: flex;
  gap: 4px;
  height: 2.2rem;
}

.mr__kv-seg {
  position: relative;
  border-radius: 0.35rem;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--surface-sunken);
}

.mr__kv-fill {
  position: absolute;
  inset: 0;
  background: var(--accent-line);
}

.mr__kv-seg.is-ask .mr__kv-fill {
  background: var(--warn-line);
}

/* hatched rather than filled: nothing was computed for this stretch */
.mr__kv-seg.is-gpu {
  background: repeating-linear-gradient(-45deg, var(--accent-fill-soft), var(--accent-fill-soft) 6px, var(--accent-solid-soft) 6px, var(--accent-solid-soft) 12px);
  border: 1px dashed var(--accent-dim);
}

.mr__kv-seg.is-lm {
  background: repeating-linear-gradient(-45deg, var(--info-fill-soft), var(--info-fill-soft) 6px, var(--info-solid-soft) 6px, var(--info-solid-soft) 12px);
  border: 1px dashed var(--info-dim);
}

.mr__kv-seg em {
  position: relative;
  font-style: normal;
  font-size: 0.72rem;
  color: var(--ink-muted);
  padding: 0 0.4rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mr__kv-seg.is-gpu em {
  color: var(--accent-text);
  font-weight: 600;
}

.mr__kv-seg.is-lm em {
  color: var(--info-text);
  font-weight: 600;
}

.mr__tiers {
  margin-top: 1.1rem;
}

.mr__tier-list {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.mr__tier {
  border: 1px dashed var(--info-dim);
  background: var(--info-fill-soft);
  color: var(--info-text);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  font-weight: 500;
}

.mr__note {
  margin-top: 1rem;
  font-size: 0.8rem;
  line-height: 1.6;
  color: var(--ink-faint);
}

@media (max-width: 767px) {
  .mr {
    padding: 1rem;
  }

  .mr__rail {
    overflow-x: auto;
  }

  .mr__svg {
    min-width: 640px;
  }

  .mr__kv-row {
    grid-template-columns: 1fr;
    gap: 0.35rem;
  }

  .mr__kv-seg em {
    font-size: 0.66rem;
    padding: 0 0.2rem;
  }
}
</style>
