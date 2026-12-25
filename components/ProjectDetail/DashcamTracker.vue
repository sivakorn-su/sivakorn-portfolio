<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {animate, createTimeline, steps, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * A stylised dashcam frame: the road keeps moving, three tracked road users
 * keep their ids, and one of them is seen frame after frame with no plate
 * found on it. Only after enough frames does the rule raise a case — the point
 * being that a candidate comes from a pattern over a track, not one frame.
 */

const NEEDED = 8

const root = ref<HTMLElement | null>(null)
const frame = ref(1)
const noPlate = ref(0)
const flagged = ref(false)

const anims: { pause: () => void }[] = []
let tl: ReturnType<typeof createTimeline> | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const parts = () => {
  const el = root.value
  if (!el) return null
  return {
    lanes: [...el.querySelectorAll<SVGLineElement>('.dt-lane')],
    vehicles: [...el.querySelectorAll<SVGGElement>('.dt-vehicle')],
    boxes: [...el.querySelectorAll<SVGRectElement>('.dt-box')],
    counter: el.querySelector<SVGGElement>('.dt-counter')!,
    tag: el.querySelector<SVGGElement>('.dt-case-tag')!,
    card: el.querySelector<SVGGElement>('.dt-card')!
  }
}

const stopAll = () => {
  anims.splice(0).forEach(a => a.pause())
  tl?.revert()
  tl = null
}

const prime = () => {
  const p = parts()
  if (!p || reduced()) return
  utils.set([...p.vehicles, p.counter, p.tag, p.card], {opacity: 0})
}

const play = () => {
  const p = parts()
  if (!p) return
  stopAll()

  if (reduced()) {
    utils.set([...p.vehicles, p.counter, p.tag], {opacity: 1})
    utils.set(p.card, {opacity: 0})
    noPlate.value = NEEDED
    flagged.value = true
    return
  }

  flagged.value = false
  noPlate.value = 0

  // the road: dashes stream toward the camera for as long as it is on screen
  anims.push(animate(p.lanes, {strokeDashoffset: [0, -40], duration: 520, ease: 'linear', loop: true}))

  // frame clock in the corner
  const clock = {f: 1}
  anims.push(animate(clock, {
    f: 999, duration: 999 * 66, ease: 'linear', loop: true,
    onUpdate: () => { frame.value = Math.floor(clock.f) }
  }))

  // road users drift the way they would between frames
  utils.set(p.vehicles, {opacity: 0})
  anims.push(animate(p.vehicles, {opacity: [0, 1], duration: 500, delay: (_: unknown, i: number) => i * 160}))
  const drift = [
    {translateX: [0, -10], translateY: [0, 8], scale: [1, 1.05], duration: 2600},
    {translateX: [0, 6], translateY: [0, -3], scale: [1, 0.97], duration: 3400},
    {translateX: [0, 14], translateY: [0, 10], scale: [1, 1.07], duration: 3000}
  ]
  p.vehicles.forEach((v, i) => {
    anims.push(animate(v, {...drift[i], ease: 'inOut(2)', loop: true, alternate: true}))
  })

  // the rule: count frames with no plate on track #12, then raise the case
  const count = {n: 0}
  tl = createTimeline({loop: true, loopDelay: 1200, delay: 900})
  tl.call(() => {
    flagged.value = false
    noPlate.value = 0
    count.n = 0
  }, 0)
  tl.set([p.tag, p.card], {opacity: 0, translateX: 0, translateY: 0})
  tl.add(p.counter, {opacity: [0, 1], duration: 300}, 0)
  tl.add(count, {
    n: NEEDED,
    duration: 2800,
    ease: steps(NEEDED),
    onUpdate: () => { noPlate.value = Math.round(count.n) }
  }, 300)
  tl.call(() => { flagged.value = true }, 3150)
  tl.add(p.tag, {opacity: [0, 1], translateY: [8, 0], duration: 350, ease: 'out(3)'}, 3150)
  tl.add(p.card, {opacity: [0, 1], translateX: [-170, 0], translateY: [-120, 0], scale: [0.6, 1], duration: 900, ease: 'inOut(2)'}, 3700)
  tl.add([p.counter, p.tag], {opacity: 0, duration: 400}, 6200)
  tl.add(p.card, {opacity: 0, duration: 400}, 6400)
}

usePlayInView(root, play, prime)

onBeforeUnmount(stopAll)
</script>

<template>
  <figure ref="root" class="dt">
    <div class="dt__bar">
      <h3 class="dt__title">One clip, three tracks, one candidate</h3>
      <button class="dt__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <svg class="dt__svg" role="img" viewBox="0 0 800 360"
         aria-label="A dashcam view with a motorcycle, a car and a second car tracked by id. The second car is seen for eight frames with no plate found, so the missing-plate rule raises a case and saves it.">
      <defs>
        <clipPath id="dt-clip">
          <rect height="360" rx="12" width="800"/>
        </clipPath>
      </defs>

      <g clip-path="url(#dt-clip)">
        <rect class="dt-sky" height="150" width="800"/>
        <polygon class="dt-road" points="330,140 470,140 800,360 0,360"/>
        <line class="dt-edge" x1="330" x2="0" y1="140" y2="360"/>
        <line class="dt-edge" x1="470" x2="800" y1="140" y2="360"/>
        <line class="dt-lane" x1="377" x2="267" y1="140" y2="360"/>
        <line class="dt-lane" x1="423" x2="533" y1="140" y2="360"/>

        <!-- motorcycle, left lane, plate found -->
        <g class="dt-vehicle">
          <rect class="dt-body dt-body--bike" height="58" rx="10" width="26" x="182" y="236"/>
          <rect class="dt-plate" height="9" width="18" x="186" y="282"/>
          <rect class="dt-box" height="82" width="54" x="168" y="222"/>
          <rect class="dt-tag-bg" height="17" width="104" x="168" y="203"/>
          <text class="dt-tag" x="173" y="215">motorcycle #4 · 0.91</text>
        </g>

        <!-- car ahead, centre, plate found -->
        <g class="dt-vehicle">
          <rect class="dt-body dt-body--car" height="36" rx="7" width="62" x="370" y="168"/>
          <rect class="dt-plate" height="7" width="20" x="391" y="194"/>
          <rect class="dt-box" height="50" width="78" x="362" y="161"/>
          <rect class="dt-tag-bg" height="17" width="80" x="362" y="142"/>
          <text class="dt-tag" x="367" y="154">car #7 · 0.88</text>
        </g>

        <!-- car, right lane, no plate anywhere -->
        <g class="dt-vehicle">
          <rect class="dt-body dt-body--car2" height="66" rx="10" width="116" x="514" y="214"/>
          <rect class="dt-window" height="18" rx="4" width="86" x="529" y="224"/>
          <rect :class="['dt-box', {'dt-box--flag': flagged}]" height="88" width="136" x="504" y="203"/>
          <rect :class="['dt-tag-bg', {'dt-tag-bg--flag': flagged}]" height="17" width="84" x="504" y="184"/>
          <text class="dt-tag" x="509" y="196">car #12 · 0.93</text>
        </g>

        <g class="dt-counter">
          <rect class="dt-counter__bg" height="26" rx="6" width="176" x="560" y="306"/>
          <text class="dt-counter__text" x="572" y="323">no plate on #12 · {{ noPlate }}/{{ NEEDED }} frames</text>
        </g>

        <g class="dt-case-tag">
          <rect class="dt-case-tag__bg" height="26" rx="6" width="196" x="474" y="150"/>
          <text class="dt-case-tag__text" x="486" y="167">missing_plate → case raised</text>
        </g>

        <text class="dt-hud" x="16" y="26">frame {{ String(frame).padStart(4, '0') }}</text>
        <text class="dt-hud" text-anchor="end" x="784" y="26">yolo11n · ByteTrack</text>
      </g>

      <g class="dt-card">
        <rect height="64" rx="8" width="170" x="616" y="24"/>
        <text class="dt-card__title" x="630" y="46">case_031/</text>
        <text class="dt-card__line" x="630" y="64">snapshot · plate · clip</text>
        <text class="dt-card__line" x="630" y="79">time + GPS in case.json</text>
      </g>
    </svg>

    <figcaption class="dt__caption">
      ByteTrack keeps each road user under one id, so a rule can wait for a pattern across many frames before it
      calls anything a candidate. A single bad frame never raises a case.
    </figcaption>
  </figure>
</template>

<style scoped>
.dt {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.dt__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.dt__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ink);
}

.dt__replay {
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.dt__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.dt__svg {
  width: 100%;
  height: auto;
  display: block;
  overflow: visible;
}

.dt-sky { fill: #1f2937; }
.dt-road { fill: #374151; }
.dt-edge { stroke: #9ca3af; stroke-width: 3; }

.dt-lane {
  stroke: #f9fafb;
  stroke-width: 3;
  stroke-dasharray: 18 22;
}

.dt-vehicle {
  transform-box: fill-box;
  transform-origin: center bottom;
}

.dt-body--bike { fill: #f59e0b; }
.dt-body--car { fill: #60a5fa; }
.dt-body--car2 { fill: #e5e7eb; }
.dt-window { fill: #6b7280; }
.dt-plate { fill: #fff; stroke: #111827; stroke-width: 1; }

.dt-box {
  fill: none;
  stroke: #22c55e;
  stroke-width: 2.5;
  transition: stroke 0.25s;
}

.dt-box--flag { stroke: #ef4444; }

.dt-tag-bg {
  fill: #22c55e;
  transition: fill 0.25s;
}

.dt-tag-bg--flag { fill: #ef4444; }

.dt-tag {
  font-size: 10px;
  font-weight: 700;
  fill: #052e16;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.dt-counter, .dt-case-tag, .dt-card {
  opacity: 0;
}

.dt-counter__bg { fill: rgba(17, 24, 39, 0.85); }

.dt-counter__text {
  font-size: 11px;
  fill: #fde68a;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.dt-case-tag__bg { fill: #ef4444; }

.dt-case-tag__text {
  font-size: 12px;
  font-weight: 700;
  fill: #fff;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.dt-hud {
  font-size: 12px;
  fill: #d1d5db;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.dt-card {
  transform-box: fill-box;
  transform-origin: center;
}

.dt-card rect { fill: #fff; stroke: #7c3aed; stroke-width: 2; }
.dt-card__title { font-size: 13px; font-weight: 700; fill: #4c1d95; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.dt-card__line { font-size: 11px; fill: #4b5563; }

.dt__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}
</style>
