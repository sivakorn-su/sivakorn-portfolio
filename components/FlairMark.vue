<script lang="ts" setup>
import {computed, onBeforeUnmount, onMounted, ref, useId} from 'vue'
import gsap from 'gsap'

/**
 * A looping mark, built on GSAP's masked-shapes demo.
 *
 * The trick it teaches is that the things being animated are the shapes inside
 * an SVG `<mask>`, not the artwork. A circle in a mask growing from r=0 wipes the
 * fill in behind it; four rects scaling from their own corners open it like
 * shutters; a triangle and a circle scaling together cut it into a shape. The
 * artwork never moves — what changes is how much of it is allowed through.
 *
 * The demo reveals photographs from GreenSock's own asset host. These are
 * gradient fills drawn here instead, so nothing is hotlinked and the mark keeps
 * the site's own two colours.
 *
 * The timeline is the demo's, beat for beat, minus its GSDevTools call.
 */

const props = withDefaults(defineProps<{
  size?: string
  /** seconds into the loop to start at, so two marks on a page are not in lockstep */
  delay?: number
}>(), {size: '7rem', delay: 0})

/**
 * Gradients and masks are referenced by id, and a second instance on the same
 * page would otherwise point its `url(#…)` at the first one's. useId is
 * SSR-safe, unlike a module counter, which drifts across requests on the server
 * and mismatches on hydration.
 */
const uid = useId()
const ids = computed(() => ({
  amber: `fm-amber-${uid}`,
  violet: `fm-violet-${uid}`,
  mix: `fm-mix-${uid}`,
  g2: `fm-g2-${uid}`,
  g3: `fm-g3-${uid}`,
  g5: `fm-g5-${uid}`
}))

const root = ref<SVGElement | null>(null)
let ctx: gsap.Context | null = null

onMounted(() => {
  ctx = gsap.context(() => {
    gsap.set(root.value, {opacity: 1})

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      // the last beat of the loop, held: the triangle and circle fully open
      gsap.set('.fm-m5', {transformOrigin: '124 124', scale: 1})
      gsap.set('.fm-group1, .fm-group2, .fm-group3, .fm-group4', {display: 'none'})
      return
    }

    const tl = gsap.timeline({repeat: -1, repeatDelay: 0.5})

    tl.fromTo('.fm-group1', {scale: 0.1, transformOrigin: '124 124'},
        {duration: 0.35, scale: 1, ease: 'expo.inOut'})
      .to('.fm-group1', {duration: 1.2, rotate: 15, ease: 'none'}, 0.1)
      .to('.fm-group1 .fm-shape', {
        scale: (i: number) => [0.4, 0.2, 0.3][i],
        x: (i: number) => [0, 135, 100][i],
        y: (i: number) => [90, 24, 124][i],
        ease: 'back'
      }, 0.4)
      .to('.fm-group1 .fm-shape', {duration: 0.01, opacity: 0, stagger: 0.06}, 1.1)

      .to('.fm-m2', {duration: 0.4, attr: {r: '124'}, ease: 'circ'}, 1.3)
      .fromTo('.fm-group2', {scale: 1, transformOrigin: '124 124'},
          {duration: 1.5, scale: 0.9, ease: 'none'}, 1.3)
      .to('.fm-m2', {
        duration: 0.3,
        attr: {cx: (i: number) => ['+=248', '-=248'][i]},
        ease: 'sine.in'
      }, 2.45)

      .fromTo('.fm-group3', {transformOrigin: '124 124', rotate: -90},
          {duration: 0.9, rotate: 0, ease: 'expo'}, 2.6)
      .fromTo('.fm-m3',
          {transformOrigin: (i: number) => ['0 124', '124 0', '124 124', '248 124'][i], scale: 0},
          {duration: 0.4, scale: 1, ease: 'expo', stagger: -0.03}, 2.6)
      .to('.fm-group3', {duration: 0.01, scale: 0}, 3.7)

      .from('.fm-group4 .fm-shape', {duration: 0.01, opacity: 0}, 3.8)
      .fromTo('.fm-group4', {transformOrigin: '83 124', rotate: 15, scale: 0.2},
          {duration: 0.5, rotate: 0, scale: 0.85, ease: 'bounce'}, 3.8)
      .to('.fm-group4 .fm-shape', {duration: 0.01, opacity: 0}, 4.7)

      .fromTo('.fm-m5p', {transformOrigin: '124 124', scale: 0},
          {duration: 0.8, scale: 1, ease: 'expo'}, 4.7)
      .fromTo('.fm-m5c', {transformOrigin: '83 0', scale: 0},
          {scale: 1, ease: 'expo'}, 4.7)

    // start partway in, so two marks on one page are not in step
    if (props.delay) tl.seek(props.delay)
  }, root.value!)
})

onBeforeUnmount(() => ctx?.revert())
</script>

<template>
  <svg
      ref="root"
      :style="{ width: props.size }"
      aria-hidden="true"
      class="fm"
      viewBox="0 0 248 248"
      xmlns="http://www.w3.org/2000/svg"
  >
    <defs>
      <linearGradient :id="ids.amber" x1="0" x2="1" y1="0" y2="1">
        <stop class="fm-s-warn-a" offset="0"/>
        <stop class="fm-s-warn-b" offset="1"/>
      </linearGradient>
      <linearGradient :id="ids.violet" x1="0" x2="1" y1="0" y2="1">
        <stop class="fm-s-acc-a" offset="0"/>
        <stop class="fm-s-acc-b" offset="1"/>
      </linearGradient>
      <linearGradient :id="ids.mix" x1="0" x2="1" y1="1" y2="0">
        <stop class="fm-s-mix-a" offset="0"/>
        <stop class="fm-s-mix-b" offset="1"/>
      </linearGradient>
    </defs>

    <!-- 1. three marks that spring apart, then blink out one at a time -->
    <g class="fm-group1">
      <rect class="fm-shape" :fill="`url(#${ids.amber})`" height="248" rx="124" width="248"/>
      <rect class="fm-shape" :fill="`url(#${ids.violet})`" height="248" rx="46" width="248"/>
      <path
          class="fm-shape"
          d="M124 0 L248 124 L124 248 L0 124 Z"
          :fill="`url(#${ids.mix})`"
      />
    </g>

    <!-- 2. two circles grow from the poles to wipe the fill in, then slide apart -->
    <g class="fm-group2">
      <rect :fill="`url(#${ids.violet})`" height="248" :mask="`url(#${ids.g2})`" width="248"/>
    </g>
    <!-- mask fills are opacity, not colour: white lets the shape through -->
      <mask :id="ids.g2" fill="#fff">
      <circle class="fm-m2" cx="124" cy="0" r="0"/>
      <circle class="fm-m2" cx="124" cy="248" r="0"/>
    </mask>

    <!-- 3. four shutters open from their own corners while the whole thing turns -->
    <g class="fm-group3">
      <rect :fill="`url(#${ids.mix})`" height="248" :mask="`url(#${ids.g3})`" width="248"/>
    </g>
    <mask :id="ids.g3" fill="#fff">
      <rect class="fm-m3" height="124" width="124" x="0" y="0"/>
      <rect class="fm-m3" height="124" width="124" x="124" y="0"/>
      <rect class="fm-m3" height="124" width="124" x="0" y="124"/>
      <rect class="fm-m3" height="124" width="124" x="124" y="124"/>
    </mask>

    <!-- 4. a single mark that bounces in and out -->
    <g class="fm-group4">
      <rect class="fm-shape" :fill="`url(#${ids.amber})`" height="166" rx="83" width="166" x="70" y="41"/>
    </g>

    <!-- 5. a triangle and a circle cutting the last shape out of the fill -->
    <g class="fm-group5">
      <rect :fill="`url(#${ids.mix})`" height="248" :mask="`url(#${ids.g5})`" width="248"/>
    </g>
    <mask :id="ids.g5" fill="#fff">
      <path class="fm-m5 fm-m5p" d="M0 248h248L124 0 0 247z"/>
      <circle class="fm-m5 fm-m5c" cx="124" cy="83" r="83"/>
    </mask>
  </svg>
</template>

<style scoped>
.fm {
  display: block;
  height: auto;
  opacity: 0;
  overflow: visible;
}

/* gradient stops, as CSS so they follow the theme */
.fm-s-warn-a { stop-color: var(--warn-solid-soft); }
.fm-s-warn-b { stop-color: var(--chart-3); }
.fm-s-acc-a { stop-color: var(--accent-solid-soft); }
.fm-s-acc-b { stop-color: var(--accent-text); }
.fm-s-mix-a { stop-color: var(--accent-link); }
.fm-s-mix-b { stop-color: var(--warn-solid); }
</style>
