<script lang="ts" setup>
import {onMounted, onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'

const names = ['Sivakorn', 'Suttisom']

// rotation pivots in the SVG's own user space, so each shape spins about itself
const shapeOrigins = ['580 110', '450 180', '300 183']

const root = ref<HTMLElement | null>(null)
let ctx: gsap.Context | null = null

onMounted(() => {
  ctx = gsap.context((self) => {
    const clips = self.selector!('.clip') as HTMLElement[]
    const glyphs = self.selector!('.glyph') as HTMLElement[]
    const shapes = self.selector!('.shape') as SVGElement[]

    // .from() only writes its start state a tick after mount, so the block is
    // hidden in CSS until here to avoid a one-frame flash of the final layout
    gsap.set('.intro-stage', {opacity: 1})

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

    // gsap.com's hero mechanic: every glyph swings up out of its own mask on a
    // tight stagger, with the decorative shapes dropping in just behind it
    const tl = gsap.timeline({defaults: {ease: 'power4.out'}})

    tl.from(clips, {rotateX: -72, duration: 1, stagger: 0.04}, 0)
      .from(glyphs, {yPercent: 112, duration: 1, stagger: 0.04}, 0)
      .from('.tagline', {yPercent: 130, opacity: 0, duration: 0.8}, 0.95)

    // tweened one at a time so each shape spins about its own centre, then
    // settles back onto the exact spot it occupies in the static layout
    shapes.forEach((el, i) => {
      tl.from(el, {
        svgOrigin: shapeOrigins[i],
        scale: 0,
        rotate: i % 2 ? -220 : 220,
        duration: 1.2,
        ease: 'back.out(1.5)'
      }, 0.45 + i * 0.12)
    })
  }, root.value!)
})

onBeforeUnmount(() => ctx?.revert())
</script>

<template>
  <div ref="root" class="container mx-auto max-w-4xl px-4 sm:px-6 lg:px-8 py-16 lg:py-28 mt-28 relative">
    <div class="intro-stage flex flex-row items-center">
      <div class="space-y-4 z-10">
        <h1
            v-for="(name, ni) in names"
            :key="ni"
            :aria-label="name"
            :class="['name-text text-8xl md:text-9xl font-bold text-ink', ni === 1 && 'ml-8 md:ml-10']"
        >
          <span
              v-for="(char, ci) in [...name]"
              :key="ci"
              aria-hidden="true"
              class="clip"
          ><span class="glyph">{{ char }}</span></span>
        </h1>

        <div class="name-text text-xl text-ink-muted underline">
          <span class="tagline-clip"><span class="tagline">🧑‍💻 Full-Stack Developer</span></span>
        </div>
      </div>
      <svg
          class="absolute right-0 top-1/2 -translate-y-1/2 w-96 md:w-[500px] opacity-70"
          viewBox="0 0 700 300"
          xmlns="http://www.w3.org/2000/svg"
      >
        <!-- Square (bottom layer) -->
        <rect
            class="shape intro-s1"
            fill="none"
            height="200"
            stroke-width="20"
            width="200"
            x="480"
            y="10"
        />
        <!-- Circle (middle layer) -->
        <circle
            class="shape intro-s2"
            cx="450"
            cy="180"
            fill="none"
            r="100"
            stroke-width="20"
        />
        <!-- Triangle (top layer) -->
        <path
            class="shape intro-s3"
            d="M300 90 L380 230 L220 230 Z"
            fill="none"
            stroke-width="20"
        />
      </svg>
    </div>
  </div>
</template>

<style scoped>
.intro-stage {
  opacity: 0;
}

.name-text {
  perspective: 900px;
}

/* one mask per glyph, so each letter can swing up out of its own box */
.clip {
  display: inline-block;
  overflow: hidden;
  vertical-align: bottom;
  transform-origin: 50% 100%;
}

.glyph {
  display: inline-block;
  will-change: transform;
}

/* the tagline has descenders, so give its mask room below the baseline */
.tagline-clip {
  display: inline-block;
  overflow: hidden;
  padding-bottom: 0.2em;
  margin-bottom: -0.2em;
  vertical-align: bottom;
}

.tagline {
  display: inline-block;
  will-change: transform;
}

.intro-s1 { stroke: var(--chart-7); }
.intro-s2 { stroke: var(--chart-8); }
.intro-s3 { stroke: var(--chart-3); }
</style>
