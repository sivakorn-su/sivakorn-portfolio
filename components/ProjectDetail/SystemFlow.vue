<script lang="ts" setup>
import {computed,onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * The whole path end to end, one stop per card, shown rather than described.
 *
 * Each card carries a small scene that acts out its step — a document being
 * sliced, words scattering into a cloud of points, a search radius closing on
 * three of them — and one line of text underneath. Someone who has never heard
 * of retrieval should be able to follow the pictures alone.
 *
 * The track is dragged sideways by a single pinned, scrubbed tween, and
 * everything else hangs off it through ScrollTrigger's `containerAnimation`, so
 * a scene plays on its card's horizontal position rather than on page offset.
 * The cards sit in a perspective container and turn as they cross, which is
 * what gives the row depth.
 *
 * Headings deliberately do not animate. An earlier pass scattered their
 * characters and the result could not be read, which defeats the point.
 */

const {tm} = useI18n()

/** product, model and service names are tags, and stay verbatim in both branches */
const copy = tm({
  en: {
    lanes: [
      {name: 'Ahead of time', hint: 'building the knowledge base'},
      {name: 'When someone asks', hint: 'all of it while they wait'}
    ],
    stops: [
      {title: 'Documents go in', body: 'Handbooks, policies and contracts, read into plain text with their source kept alongside.'},
      {title: 'Cut into passages', body: 'Small enough to search, overlapping so nothing falls between two slices.'},
      {title: 'LightRAG draws the connections', body: 'It pulls out who and what each passage mentions, and how they relate to each other.'},
      {title: 'Text becomes points in space', body: 'bge-m3 places each passage so that things about the same subject land near each other.'},
      {title: 'Stored in Qdrant', body: 'The points and the connections wait here until somebody asks something.'},
      {title: 'Someone asks', body: 'A question typed into the chat. Everything after this happens while they wait.'},
      {title: 'Credits are checked', body: 'Deducted first, so a request that cannot be paid for never reaches a model.'},
      {title: 'The question is placed too', body: 'Same model as the documents, so it lands beside the passages that answer it.'},
      {title: 'The nearest passages come back', body: 'Closest by meaning, plus whatever the connections say belongs with them.'},
      {title: 'One request is assembled', body: 'Instructions, the passages that came back, and the question, in that order.'},
      {title: 'A model answers', body: 'LiteLLM decides which one. The models kept in-house run on vLLM.'},
      {title: 'The answer arrives', body: 'In the same window, with the passages it leaned on cited underneath.'}
    ],
    backToChat: 'Back to the chat',
    caption: "Twelve stops, and only the last two are the model's. Most of what makes an answer trustworthy happened before the question was ever asked.",
    retrieval: 'Retrieval',
    ingestion: 'Ingestion',
    prompt: 'Prompt'
  },
  th: {
    lanes: [
      {name: 'ทำไว้ล่วงหน้า', hint: 'สร้างคลังความรู้'},
      {name: 'ตอนมีคนถาม', hint: 'ทั้งหมดนี้ระหว่างที่เขารอ'}
    ],
    stops: [
      {title: 'เอกสารถูกป้อนเข้าไป', body: 'คู่มือ ระเบียบ และสัญญา ถูกอ่านเป็นข้อความล้วนโดยเก็บแหล่งที่มาไว้ข้างๆ'},
      {title: 'ตัดเป็นย่อหน้า', body: 'เล็กพอจะค้นได้ และเหลื่อมกันไว้ จะได้ไม่มีอะไรตกร่องระหว่างสองชิ้น'},
      {title: 'LightRAG ลากเส้นความเชื่อมโยง', body: 'มันดึงออกมาว่าย่อหน้าแต่ละอันพูดถึงใครและอะไร และสิ่งเหล่านั้นเกี่ยวข้องกันยังไง'},
      {title: 'ข้อความกลายเป็นจุดในปริภูมิ', body: 'bge-m3 วางแต่ละย่อหน้าให้เรื่องที่เกี่ยวกับหัวข้อเดียวกันไปตกอยู่ใกล้กัน'},
      {title: 'เก็บไว้ใน Qdrant', body: 'จุดและความเชื่อมโยงรออยู่ตรงนี้ จนกว่าจะมีใครถามอะไรขึ้นมา'},
      {title: 'มีคนถาม', body: 'คำถามที่พิมพ์ลงในแชท ทุกอย่างหลังจากนี้เกิดขึ้นระหว่างที่เขารออยู่'},
      {title: 'เครดิตถูกตรวจ', body: 'หักก่อน คำขอที่จ่ายไม่ไหวจึงไปไม่ถึงโมเดลเลย'},
      {title: 'คำถามถูกวางลงด้วย', body: 'ใช้โมเดลเดียวกับตอนอ่านเอกสาร มันจึงไปตกข้างๆ ย่อหน้าที่ตอบมันได้'},
      {title: 'ย่อหน้าที่ใกล้ที่สุดกลับมา', body: 'ใกล้ที่สุดโดยความหมาย บวกกับสิ่งที่ความเชื่อมโยงบอกว่าควรมาด้วยกัน'},
      {title: 'ประกอบเป็นคำขอเดียว', body: 'คำสั่ง ย่อหน้าที่ค้นได้ แล้วก็คำถาม เรียงตามลำดับนั้น'},
      {title: 'โมเดลตอบ', body: 'LiteLLM ตัดสินว่าตัวไหน ส่วนโมเดลที่เก็บไว้ในบ้านรันบน vLLM'},
      {title: 'คำตอบมาถึง', body: 'ในหน้าต่างเดิม พร้อมอ้างอิงย่อหน้าที่มันพิงไว้ข้างใต้'}
    ],
    backToChat: 'กลับไปที่แชท',
    caption: 'สิบสองจุด และมีแค่สองจุดสุดท้ายที่เป็นของโมเดล สิ่งที่ทำให้คำตอบน่าเชื่อถือส่วนใหญ่เกิดขึ้นไปแล้วก่อนที่จะมีใครถามคำถามด้วยซ้ำ',
    retrieval: 'การค้นคืน',
    ingestion: 'การนำเข้า',
    prompt: 'Prompt'
  }
})

/** structure and tags, shared by both languages */
const SHAPE = [
  {lane: 0, scene: 'ingest', tag: 'ingestion'},
  {lane: 0, scene: 'chunk', tag: 'ingestion'},
  {lane: 0, scene: 'graph', tag: 'LightRAG'},
  {lane: 0, scene: 'embed', tag: 'bge-m3'},
  {lane: 0, scene: 'store', tag: 'Qdrant'},
  {lane: 1, scene: 'ask', tag: 'OpenWebUI'},
  {lane: 1, scene: 'quota', tag: 'FastAPI'},
  {lane: 1, scene: 'embedq', tag: 'bge-m3'},
  {lane: 1, scene: 'retrieve', tag: 'retrieval'},
  {lane: 1, scene: 'prompt', tag: 'prompt'},
  {lane: 1, scene: 'generate', tag: 'LiteLLM · vLLM'},
  {lane: 1, scene: 'reply', tag: 'backToChat'}
] as const

/** a tag that names a concept is translated; one that names a product is not */
const TRANSLATED_TAGS = new Set(['ingestion', 'retrieval', 'prompt', 'backToChat'])

const stops = computed(() => SHAPE.map((sh, i) => ({
  lane: sh.lane,
  scene: sh.scene,
  tag: TRANSLATED_TAGS.has(sh.tag) ? copy.value[sh.tag as 'ingestion'] : sh.tag,
  title: copy.value.stops[i].title,
  body: copy.value.stops[i].body
})))

const lanes = computed(() => copy.value.lanes)

const laneCounts = computed(() => [
  stops.value.filter(s => s.lane === 0).length,
  stops.value.filter(s => s.lane === 1).length
])

const active = ref(0)

/** every scene animates the same way: things arrive, in order, as the card crosses */
type Build = (tl: gsap.core.Timeline, q: gsap.utils.SelectorFunc) => void

const SCENES: Record<string, Build> = {
  ingest: (tl, q) => {
    tl.from(q('.s-doc'), {x: -80, autoAlpha: 0, stagger: 0.14, ease: 'power2.out'})
  },
  chunk: (tl, q) => {
    tl.from(q('.s-whole'), {autoAlpha: 0, ease: 'none'})
      .from(q('.s-arrow'), {autoAlpha: 0, x: -8}, 0.1)
      .from(q('.s-slice'), {scaleX: 0, autoAlpha: 0, stagger: 0.1, ease: 'power2.out'}, 0.2)
  },
  graph: (tl, q) => {
    tl.from(q('.s-node'), {scale: 0, autoAlpha: 0, stagger: 0.08, ease: 'back.out(2)'})
  },
  embed: (tl, q) => {
    tl.from(q('.s-line'), {scaleX: 0, stagger: 0.08, ease: 'power2.out'})
      .from(q('.s-arrow'), {autoAlpha: 0, x: -8}, 0.2)
      .from(q('.s-dot'), {scale: 0, autoAlpha: 0, stagger: 0.035, ease: 'back.out(2)'}, 0.3)
  },
  store: (tl, q) => {
    tl.from(q('.s-jar'), {autoAlpha: 0, y: 10, ease: 'power2.out'})
      .from(q('.s-fall'), {y: -42, autoAlpha: 0, stagger: 0.09, ease: 'power2.in'}, 0.15)
      .from(q('.s-fill'), {scaleY: 0, ease: 'power1.out'}, 0.45)
  },
  ask: (tl, q) => {
    tl.from(q('.s-bubble'), {scale: 0.55, autoAlpha: 0, ease: 'back.out(1.6)'})
      .from(q('.s-typing'), {scale: 0, autoAlpha: 0, stagger: 0.1, ease: 'back.out(2)'}, 0.25)
      .from(q('.s-cursor'), {autoAlpha: 0}, 0.55)
  },
  quota: (tl, q) => {
    tl.from(q('.s-meter'), {autoAlpha: 0, ease: 'none'})
      .fromTo(q('.s-meter-fill'), {scaleX: 1}, {scaleX: 0.62, ease: 'power2.inOut'}, 0.2)
      .from(q('.s-coin'), {y: 16, autoAlpha: 0, stagger: 0.09, ease: 'back.out(2)'}, 0.3)
  },
  embedq: (tl, q) => {
    tl.from(q('.s-dot'), {scale: 0, autoAlpha: 0, stagger: 0.03, ease: 'back.out(2)'})
      .from(q('.s-ask-dot'), {x: -85, y: 28, autoAlpha: 0, ease: 'power2.out'}, 0.3)
      .from(q('.s-halo'), {scale: 0, autoAlpha: 0, ease: 'back.out(2)'}, 0.6)
  },
  retrieve: (tl, q) => {
    tl.from(q('.s-dot'), {scale: 0, autoAlpha: 0, stagger: 0.03, ease: 'back.out(2)'})
      .from(q('.s-radius'), {scale: 0.15, autoAlpha: 0, ease: 'power2.out'}, 0.3)
      .from(q('.s-hit'), {scale: 0, autoAlpha: 0, stagger: 0.12, ease: 'back.out(2)'}, 0.55)
  },
  prompt: (tl, q) => {
    tl.from(q('.s-part'), {
      x: (i: number) => (i % 2 ? 80 : -80),
      autoAlpha: 0,
      stagger: 0.1,
      ease: 'power2.out'
    })
      .from(q('.s-brace'), {autoAlpha: 0, scaleY: 0.4, ease: 'power2.out'}, 0.45)
  },
  generate: (tl, q) => {
    tl.from(q('.s-chip'), {scale: 0.5, autoAlpha: 0, ease: 'back.out(1.8)'})
      .from(q('.s-pin'), {scaleY: 0, autoAlpha: 0, stagger: 0.05, ease: 'power2.out'}, 0.2)
      .from(q('.s-wave'), {scale: 0.35, autoAlpha: 0, stagger: 0.14, ease: 'power2.out'}, 0.4)
  },
  reply: (tl, q) => {
    tl.from(q('.s-bubble'), {scale: 0.55, autoAlpha: 0, ease: 'back.out(1.6)'})
      .from(q('.s-reply-line'), {scaleX: 0, stagger: 0.12, ease: 'power2.out'}, 0.25)
      .from(q('.s-cite'), {autoAlpha: 0, y: 8, ease: 'power2.out'}, 0.75)
  }
}

const root = ref<HTMLElement | null>(null)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)

  // Children mount before parents, so this runs before layouts/default.vue has
  // created ScrollSmoother. A trigger built now would measure a pre-smoother
  // layout and pick its pinType before #smooth-content is transformed — and
  // refresh() never re-derives pinType. Deferring a tick fixes both.
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return

    mm = gsap.matchMedia()

    mm.add('(min-width: 1000px) and (prefers-reduced-motion: no-preference)', () => {
      el.classList.add('is-scrubbed')

      const stage = el.querySelector<HTMLElement>('.sfx__stage')!
      const viewport = el.querySelector<HTMLElement>('.sfx__viewport')!
      const track = el.querySelector<HTMLElement>('.sfx__track')!
      const cards = gsap.utils.toArray<HTMLElement>('.sfx__stop', el)

      const distance = () => Math.max(0, track.scrollWidth - viewport.clientWidth)

      // one pinned tween drives the whole track; every trigger below is measured
      // against this rather than against the window
      const scrollTween = gsap.to(track, {
        x: () => -distance(),
        ease: 'none',
        scrollTrigger: {
          trigger: stage,
          pin: true,
          pinType: 'transform',
          scrub: 0.6,
          start: 'center center',
          end: () => '+=' + distance(),
          invalidateOnRefresh: true
        }
      })

      cards.forEach((card, i) => {
        const q = gsap.utils.selector(card)

        // the turn that gives the row depth: a card faces the reader as it
        // reaches the middle and turns away again on its way out
        gsap.timeline({
          scrollTrigger: {
            trigger: card,
            containerAnimation: scrollTween,
            start: 'left 100%',
            end: 'right 0%',
            scrub: 1
          }
        })
            .fromTo(card, {rotateY: 16}, {rotateY: -16, ease: 'none', duration: 1}, 0)
            .fromTo(card, {scale: 0.9, autoAlpha: 0.3}, {scale: 1, autoAlpha: 1, ease: 'none', duration: 0.45}, 0)
            .to(card, {scale: 0.9, autoAlpha: 0.3, ease: 'none', duration: 0.45}, 0.55)

        // the connecting lines in the graph scene are drawn rather than faded
        q('.s-edge').forEach((p) => {
          const len = (p as SVGPathElement).getTotalLength()
          gsap.set(p, {strokeDasharray: len, strokeDashoffset: len})
        })

        // the scene itself, played out while the card is on its way in
        const tl = gsap.timeline({
          defaults: {duration: 0.5},
          scrollTrigger: {
            trigger: card,
            containerAnimation: scrollTween,
            start: 'left 95%',
            end: 'left 42%',
            scrub: 1
          }
        })
        SCENES[stops.value[i].scene]?.(tl, q)

        const edges = q('.s-edge')
        if (edges.length) tl.to(edges, {strokeDashoffset: 0, stagger: 0.08, ease: 'none'}, 0.3)

        // the rail above only needs to know which card is under the reader
        ScrollTrigger.create({
          trigger: card,
          containerAnimation: scrollTween,
          start: 'left 70%',
          end: 'right 30%',
          onToggle: (self) => {
            if (self.isActive) active.value = i
          }
        })
      })

      // the pin-spacer this trigger just inserted changed the page height, so
      // every trigger below it is now measuring against a stale document
      setTimeout(() => ScrollTrigger.refresh(), 0)

      return () => {
        el.classList.remove('is-scrubbed')
        active.value = 0
      }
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
  <figure ref="root" class="sfx">
    <div class="sfx__stage">
      <div class="sfx__rail">
        <p
            v-for="(lane, li) in lanes"
            :key="lane.name"
            :class="['sfx__lane-name', li === 1 && 'is-live']"
            :style="{ gridColumn: `span ${laneCounts[li]}` }"
        >
          {{ lane.name }}
          <span class="sfx__lane-hint">{{ lane.hint }}</span>
        </p>

        <i
            v-for="(stop, i) in stops"
            :key="`dot-${i}`"
            :class="['sfx__dot', stop.lane === 1 && 'is-live', { 'is-on': active >= i }]"
        ></i>
      </div>

      <div class="sfx__viewport">
        <div class="sfx__track">
          <div aria-hidden="true" class="sfx__lead"></div>

          <article
              v-for="(stop, i) in stops"
              :key="stop.title"
              :class="['sfx__stop', stop.lane === 1 && 'is-live']"
          >
            <div aria-hidden="true" class="sfx__scene">
              <svg viewBox="0 0 200 104">
                <!-- documents arriving -->
                <g v-if="stop.scene === 'ingest'">
                  <g v-for="d in 3" :key="d" :transform="`translate(${30 + (d - 1) * 46}, 26)`" class="s-doc">
                    <rect class="sc-fill" height="52" rx="4" width="38"/>
                    <rect class="sc-mark" height="4" rx="2" width="22" x="8" y="13"/>
                    <rect class="sc-mark" height="4" rx="2" width="22" x="8" y="23"/>
                    <rect class="sc-mark" height="4" rx="2" width="14" x="8" y="33"/>
                  </g>
                </g>

                <!-- one document sliced into passages -->
                <g v-else-if="stop.scene === 'chunk'">
                  <rect class="s-whole sc-fill" height="58" rx="4" width="42" x="16" y="23"/>
                  <path class="s-arrow sc-stroke" d="M70 52h22m-6-5 6 5-6 5"/>
                  <rect
                      v-for="s in 4" :key="s"
                      :y="21 + (s - 1) * 16"
                      class="s-slice sc-solid"
                      height="11" rx="3" width="78" x="104"
                  />
                </g>

                <!-- entities and the relationships between them -->
                <g v-else-if="stop.scene === 'graph'">
                  <path class="s-edge sc-stroke" d="M56 34 L104 26"/>
                  <path class="s-edge sc-stroke" d="M56 34 L74 72"/>
                  <path class="s-edge sc-stroke" d="M104 26 L150 48"/>
                  <path class="s-edge sc-stroke" d="M74 72 L124 82"/>
                  <path class="s-edge sc-stroke" d="M150 48 L124 82"/>
                  <circle class="s-node sc-solid" cx="56" cy="34" r="9"/>
                  <circle class="s-node sc-solid" cx="104" cy="26" r="7"/>
                  <circle class="s-node sc-solid" cx="150" cy="48" r="8"/>
                  <circle class="s-node sc-solid" cx="74" cy="72" r="7"/>
                  <circle class="s-node sc-solid" cx="124" cy="82" r="9"/>
                </g>

                <!-- words turning into a cloud of points -->
                <g v-else-if="stop.scene === 'embed'">
                  <rect class="s-line sc-mark" height="6" rx="3" width="46" x="14" y="32"/>
                  <rect class="s-line sc-mark" height="6" rx="3" width="46" x="14" y="48"/>
                  <rect class="s-line sc-mark" height="6" rx="3" width="30" x="14" y="64"/>
                  <path class="s-arrow sc-stroke" d="M72 52h22m-6-5 6 5-6 5"/>
                  <circle
                      v-for="d in 12" :key="d"
                      :cx="112 + ((d - 1) % 4) * 24"
                      :cy="28 + Math.floor((d - 1) / 4) * 24"
                      class="s-dot sc-solid" r="5.5"
                  />
                </g>

                <!-- points settling into the store -->
                <g v-else-if="stop.scene === 'store'">
                  <circle v-for="d in 5" :key="d" :cx="52 + (d - 1) * 24" class="s-fall sc-solid" cy="14" r="5"/>
                  <path class="s-fill sc-fill-solid" d="M62 62c0 5 17 9 38 9s38-4 38-9v18c0 5-17 9-38 9s-38-4-38-9z"/>
                  <g class="s-jar">
                    <path class="sc-stroke" d="M62 44c0-5 17-9 38-9s38 4 38 9-17 9-38 9-38-4-38-9z"/>
                    <path class="sc-stroke" d="M62 44v36c0 5 17 9 38 9s38-4 38-9V44"/>
                  </g>
                </g>

                <!-- a question being typed -->
                <g v-else-if="stop.scene === 'ask'">
                  <path
                      class="s-bubble sc-fill"
                      d="M26 18h148a6 6 0 0 1 6 6v40a6 6 0 0 1-6 6H60l-20 16V70H26a6 6 0 0 1-6-6V24a6 6 0 0 1 6-6z"
                  />
                  <circle v-for="d in 3" :key="d" :cx="66 + (d - 1) * 26" class="s-typing sc-solid" cy="44" r="6"/>
                  <rect class="s-cursor sc-solid" height="20" rx="1.5" width="3" x="146" y="34"/>
                </g>

                <!-- credits deducted before any work begins -->
                <g v-else-if="stop.scene === 'quota'">
                  <g class="s-meter">
                    <rect class="sc-track" height="18" rx="9" width="160" x="20" y="36"/>
                    <rect class="s-meter-fill sc-solid" height="18" rx="9" width="160" x="20" y="36"/>
                  </g>
                  <circle v-for="c in 3" :key="c" :cx="62 + (c - 1) * 38" class="s-coin sc-solid" cy="80" r="8"/>
                </g>

                <!-- the question lands among the passages -->
                <g v-else-if="stop.scene === 'embedq'">
                  <circle
                      v-for="d in 12" :key="d"
                      :cx="46 + ((d - 1) % 4) * 30"
                      :cy="24 + Math.floor((d - 1) / 4) * 26"
                      class="s-dot sc-muted" r="5.5"
                  />
                  <circle class="s-halo sc-ring" cx="106" cy="50" r="18"/>
                  <circle class="s-ask-dot sc-solid" cx="106" cy="50" r="8"/>
                </g>

                <!-- the nearest ones come back -->
                <g v-else-if="stop.scene === 'retrieve'">
                  <circle
                      v-for="d in 12" :key="d"
                      :cx="46 + ((d - 1) % 4) * 30"
                      :cy="24 + Math.floor((d - 1) / 4) * 26"
                      class="s-dot sc-muted" r="5.5"
                  />
                  <circle class="s-radius sc-ring" cx="106" cy="50" r="36"/>
                  <circle class="s-hit sc-solid" cx="106" cy="50" r="8"/>
                  <circle class="s-hit sc-solid" cx="76" cy="50" r="8"/>
                  <circle class="s-hit sc-solid" cx="136" cy="50" r="8"/>
                </g>

                <!-- instructions, passages and question joined into one request -->
                <g v-else-if="stop.scene === 'prompt'">
                  <rect class="s-part sc-mark" height="36" rx="4" width="34" x="22" y="32"/>
                  <rect class="s-part sc-solid" height="36" rx="4" width="44" x="60" y="32"/>
                  <rect class="s-part sc-solid" height="36" rx="4" width="44" x="108" y="32"/>
                  <rect class="s-part sc-accent" height="36" rx="4" width="24" x="156" y="32"/>
                  <path class="s-brace sc-stroke" d="M22 76v8h158v-8"/>
                </g>

                <!-- the model at work -->
                <g v-else-if="stop.scene === 'generate'">
                  <circle class="s-wave sc-ring" cx="100" cy="52" r="44"/>
                  <circle class="s-wave sc-ring" cx="100" cy="52" r="32"/>
                  <rect v-for="p in 3" :key="'t' + p" :x="86 + (p - 1) * 13" class="s-pin sc-solid" height="12" rx="2"
                        width="4" y="20"/>
                  <rect v-for="p in 3" :key="'b' + p" :x="86 + (p - 1) * 13" class="s-pin sc-solid" height="12" rx="2"
                        width="4" y="72"/>
                  <g class="s-chip">
                    <rect class="sc-fill" height="42" rx="6" width="44" x="78" y="31"/>
                    <rect class="sc-solid" height="16" rx="3" width="16" x="92" y="44"/>
                  </g>
                </g>

                <!-- the answer, with its sources -->
                <g v-else>
                  <path
                      class="s-bubble sc-fill"
                      d="M26 12h148a6 6 0 0 1 6 6v42a6 6 0 0 1-6 6h-14v16l-20-16H26a6 6 0 0 1-6-6V18a6 6 0 0 1 6-6z"
                  />
                  <rect class="s-reply-line sc-solid" height="6" rx="3" width="120" x="36" y="26"/>
                  <rect class="s-reply-line sc-solid" height="6" rx="3" width="128" x="36" y="41"/>
                  <rect class="s-reply-line sc-solid" height="6" rx="3" width="74" x="36" y="56"/>
                  <g class="s-cite">
                    <rect class="sc-mark" height="7" rx="3.5" width="48" x="36" y="90"/>
                    <rect class="sc-mark" height="7" rx="3.5" width="48" x="92" y="90"/>
                  </g>
                </g>
              </svg>
            </div>

            <div class="sfx__meta">
              <span class="sfx__num">{{ String(i + 1).padStart(2, '0') }}</span>
              <span class="sfx__tag">{{ stop.tag }}</span>
            </div>

            <h3 class="sfx__title">{{ stop.title }}</h3>
            <p class="sfx__body">{{ stop.body }}</p>
          </article>

          <div aria-hidden="true" class="sfx__tail"></div>
        </div>
      </div>
    </div>

    <figcaption class="sfx__note">
      <span>{{ copy.caption }}</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.sfx {
  background: var(--surface-sunken);
  border-top: 1px solid var(--surface-well);
  border-bottom: 1px solid var(--surface-well);
  padding: 2.5rem 0;
}

.sfx__rail {
  /* one column per stop, so every segment is the same width whichever lane it
     belongs to; flexing the lanes instead left the gaps unaccounted for and the
     two rows came out uneven */
  display: grid;
  grid-template-columns: repeat(12, 1fr); /* one per entry in `stops` */
  column-gap: 0.35rem;
  row-gap: 0.5rem;
  align-items: end;
  margin: 0 auto 1.6rem;
  max-width: 64rem;
  padding: 0 1.5rem;
}

.sfx__lane-name {
  margin: 0;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-dim);
  font-weight: 600;
}

.sfx__lane-hint {
  font-weight: 400;
  letter-spacing: 0.02em;
  text-transform: none;
  color: var(--ink-faint);
  margin-left: 0.4rem;
}

.sfx__dot {
  height: 4px;
  border-radius: 999px;
  background: var(--accent-fill);
  transition: background-color 0.35s ease;
}

.sfx__dot.is-on {
  background: var(--accent-link);
}

.sfx__dot.is-live {
  background: var(--warn-fill);
}

.sfx__dot.is-live.is-on {
  background: var(--warn-solid);
}

.sfx__lead,
.sfx__tail {
  display: none;
}

.sfx__track {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  max-width: 64rem;
  margin: 0 auto;
  padding: 0 1.5rem;
}

.sfx__stop {
  border: 1px solid var(--surface-well);
  border-top: 3px solid var(--accent-link);
  border-radius: 0.9rem;
  padding: 1.25rem 1.4rem 1.5rem;
  background: var(--surface);
}

.sfx__stop.is-live {
  border-top-color: var(--warn-solid);
}

/* ---- the scene ---------------------------------------------------------- */

.sfx__scene {
  background: var(--accent-fill-soft);
  border-radius: 0.7rem;
  padding: 0.75rem;
  margin-bottom: 1rem;
  color: var(--accent-link);
}

.sfx__stop.is-live .sfx__scene {
  background: var(--warn-fill-soft);
  color: var(--warn-icon);
}

.sfx__scene svg {
  display: block;
  width: 100%;
  height: auto;
  overflow: visible;
}

.sc-solid {
  fill: currentColor;
}

.sc-fill {
  fill: var(--on-solid);
  stroke: currentColor;
  stroke-width: 2;
}

.sc-fill-solid {
  fill: currentColor;
  opacity: 0.3;
  transform-box: fill-box;
  transform-origin: center bottom;
}

.sc-stroke {
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.sc-ring {
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-dasharray: 5 5;
  opacity: 0.65;
  transform-box: fill-box;
  transform-origin: center;
}

.sc-mark {
  fill: currentColor;
  opacity: 0.32;
}

.sc-muted {
  fill: currentColor;
  opacity: 0.22;
}

.sc-track {
  fill: currentColor;
  opacity: 0.16;
}

.sc-accent {
  fill: var(--warn-solid);
}

/* scaling an SVG shape needs its own box as the origin, not the viewport's */
.s-slice,
.s-line,
.s-meter-fill,
.s-reply-line {
  transform-box: fill-box;
  transform-origin: left center;
}

.s-pin {
  transform-box: fill-box;
  transform-origin: center;
}

.s-brace {
  transform-box: fill-box;
  transform-origin: center top;
}

.s-node,
.s-hit,
.s-halo,
.s-chip,
.s-bubble,
.s-typing,
.s-dot,
.s-coin {
  transform-box: fill-box;
  transform-origin: center;
}

/* ---- the words ---------------------------------------------------------- */

.sfx__meta {
  display: flex;
  align-items: baseline;
  gap: 0.6rem;
  margin-bottom: 0.4rem;
}

.sfx__num {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--ink-faint);
  font-variant-numeric: tabular-nums;
}

.sfx__tag {
  font-size: 0.7rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--ink-faint);
}

.sfx__title {
  font-size: 1.15rem;
  font-weight: 600;
  color: var(--ink);
  line-height: 1.3;
  margin: 0 0 0.35rem;
}

.sfx__body {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.6;
  color: var(--ink-muted);
}

.sfx__note {
  display: block;
  max-width: 64rem;
  margin: 1.4rem auto 0;
  padding: 0 1.5rem;
  font-size: 0.82rem;
  line-height: 1.6;
  color: var(--ink-faint);
}

/* ---- the horizontal form ------------------------------------------------ */

.sfx.is-scrubbed {
  padding: 0;
}

.sfx.is-scrubbed .sfx__stage {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding-top: 4rem;
}

.sfx.is-scrubbed .sfx__rail {
  max-width: none;
  padding: 0 clamp(1.5rem, 5vw, 5rem);
  margin-bottom: 2.2rem;
}

.sfx.is-scrubbed .sfx__viewport {
  overflow: hidden;
}

.sfx.is-scrubbed .sfx__track {
  flex-direction: row;
  align-items: center;
  width: max-content;
  max-width: none;
  margin: 0;
  gap: 2.2vw;
  padding: 3.5rem clamp(1.5rem, 5vw, 5rem);
  /* the shared vanishing point the cards turn against */
  perspective: 1400px;
}

/* the demo's padding-left: 100vw, as a flex item: the first stop starts off the
   right edge instead of already sitting on screen when the pin begins */
.sfx.is-scrubbed .sfx__lead {
  display: block;
  flex: 0 0 55vw;
}

/* without this the track stops with the last card pinned against the right
   edge, still turned away and dimmed — it never gets its turn facing the reader.
   Half a viewport less half a card is exactly what it needs to reach the middle. */
.sfx.is-scrubbed .sfx__tail {
  display: block;
  flex: 0 0 calc(50vw - 11rem);
}

.sfx.is-scrubbed .sfx__stop {
  flex: 0 0 clamp(19rem, 26vw, 23rem);
  width: clamp(19rem, 26vw, 23rem);
  padding: 1.4rem 1.5rem 1.7rem;
  box-shadow: 0 18px 40px -30px rgb(var(--c-ink) / 0.45);
  transform-style: preserve-3d;
  will-change: transform;
}

.sfx.is-scrubbed .sfx__scene {
  padding: 1rem;
  margin-bottom: 1.15rem;
}

.sfx.is-scrubbed .sfx__title {
  font-size: 1.3rem;
}

.sfx.is-scrubbed .sfx__note {
  max-width: none;
  padding: 0 clamp(1.5rem, 5vw, 5rem) 3rem;
  margin-top: 0;
}
</style>
