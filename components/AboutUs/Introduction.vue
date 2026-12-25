<script lang="ts" setup>
import {computed,onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import FlairMark from '~/components/FlairMark.vue'

/**
 * The name, in the shape gsap.com gives its own hero: oversized type, a turning
 * mark beside it, and a line underneath that swaps itself out a character at a
 * time rather than sitting still.
 *
 * The swap is per-slot rather than per-word: each character column rolls its
 * glyph up out of a mask and brings the next one in from below, staggered across
 * the line. Slots are padded to the longest role so nothing reflows mid-swap.
 *
 * The Home page cycles its own role line with ScrambleText; this uses a
 * different mechanic on purpose, so the two pages do not repeat a trick.
 */

const {tm} = useI18n()

/** the name is a name; only the role line has any language in it */
const copy = tm({
  en: {
    names: ['Sivakorn', 'Suttisom']
  },
  th: {
    names: ['ศิวกร', 'สุทธิสม']
  }
})

const NAMES = computed(() => copy.value.names)

/** the same in both languages: these are job titles the industry uses in English,
 *  and the slot machinery measures them once at module scope */
const ROLES = [
  'Full-Stack Developer',
  'Vue & Nuxt Developer',
  '.NET & FastAPI Dev',
  'AI Product Engineer'
]

const WIDTH = Math.max(...ROLES.map(r => r.length))
const pad = (role: string) => role.padEnd(WIDTH, ' ')

/** the slots render the first role; everything after is swapped in by gsap */
const slots = ref<string[]>([...pad(ROLES[0])])

/** a real space in an inline-block slot collapses to nothing, taking the gap with it */
const NBSP = '\u00A0'

const root = ref<HTMLElement | null>(null)
let ctx: gsap.Context | null = null
let cycle: gsap.core.Timeline | null = null

onMounted(() => {
  ctx = gsap.context((self) => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches

    const clips = self.selector!('.clip') as HTMLElement[]
    const glyphs = self.selector!('.glyph') as HTMLElement[]

    gsap.set('.intro-stage', {opacity: 1})
    if (reduced) return

    // the name arrives the way it always has: each letter swings up out of its
    // own mask
    gsap.timeline({defaults: {ease: 'power4.out'}})
        .from(clips, {rotateX: -72, duration: 1, stagger: 0.04}, 0)
        .from(glyphs, {yPercent: 112, duration: 1, stagger: 0.04}, 0)
        .from('.tagline-slot', {yPercent: 130, opacity: 0, duration: 0.8, stagger: 0.012}, 0.7)

    const roleSlots = self.selector!('.tagline-glyph') as HTMLElement[]
    let index = 0

    /** roll every column to the next role, left to right */
    const swap = () => {
      const next = pad(ROLES[(index + 1) % ROLES.length])
      const current = pad(ROLES[index])
      index = (index + 1) % ROLES.length

      const tl = gsap.timeline()

      roleSlots.forEach((glyph, i) => {
        if (current[i] === next[i]) return
        const at = i * 0.022

        tl.to(glyph, {yPercent: -115, duration: 0.3, ease: 'power2.in'}, at)
          .set(glyph, {textContent: next[i] === ' ' ? '\u00A0' : next[i], yPercent: 115}, at + 0.3)
          .to(glyph, {yPercent: 0, duration: 0.36, ease: 'power3.out'}, at + 0.32)
      })

      return tl
    }

    // one swap every few seconds, forever
    cycle = gsap.timeline({repeat: -1, repeatDelay: 2.6})
    cycle.call(() => swap())
        .to({}, {duration: 1.6})
  }, root.value!)
})

onBeforeUnmount(() => {
  cycle?.kill()
  ctx?.revert()
})
</script>

<template>
  <div ref="root" class="intro">
    <FlairMark class="mark mark--left" size="clamp(4.5rem, 9vw, 7.5rem)"/>
    <FlairMark :delay="2.8" class="mark mark--right" size="clamp(6rem, 24vw, 18rem)"/>

    <div class="intro-stage">
      <h1
          v-for="(name, ni) in NAMES"
          :key="ni"
          :aria-label="name"
          :class="['name-text', ni === 1 && 'name-text--indent']"
      >
        <span v-for="(char, ci) in [...name]" :key="ci" aria-hidden="true" class="clip"><span
            class="glyph">{{ char }}</span></span>
      </h1>

      <p :aria-label="ROLES[0]" class="tagline">
        <span v-for="(char, i) in slots" :key="i" aria-hidden="true" class="tagline-slot"><span
            class="tagline-glyph">{{ char === ' ' ? NBSP : char }}</span></span>
      </p>
    </div>
  </div>
</template>

<style scoped>
.intro {
  position: relative;
  max-width: 68rem;
  margin: 0 auto;
  padding: 7rem 1.25rem 3rem;
  overflow: hidden;
  color: var(--ink);
}

/* two marks rather than one: the name block sits left of centre and runs down
   to the right, so a single mark up at the top left leaves the whole right side
   of the block empty. The second is smaller, lower, and started partway into its
   own loop so the pair never moves in step. */
.mark {
  position: absolute;
  height: auto;
  z-index: 0;
}

.mark--left {
  top: 3.5rem;
  left: clamp(1.25rem, 14vw, 12rem);
}

.mark--right {
  /* aligned to the top of the name block rather than floated mid-way, so its
     height reads against the two lines */
  top: 6.5rem;
  right: clamp(0.5rem, 4vw, 3.5rem);
}

@media (max-width: 640px) {
  .mark--right {
    top: auto;
    bottom: 0.5rem;
    right: 0.5rem;
    opacity: 0.55;
  }
}

.intro-stage {
  position: relative;
  z-index: 1;
  opacity: 0;
}

.name-text {
  margin: 0;
  font-size: clamp(3rem, 13vw, 9.5rem);
  font-weight: 600;
  line-height: 0.94;
  letter-spacing: -0.03em;
  perspective: 900px;
}

.name-text--indent {
  margin-left: clamp(1.5rem, 9vw, 7rem);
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

.tagline {
  margin: 1.75rem 0 0;
  margin-left: clamp(0.25rem, 2vw, 1rem);
  font-size: clamp(1rem, 2.4vw, 1.75rem);
  font-weight: 500;
  letter-spacing: 0.01em;
  color: var(--ink-muted);
  white-space: nowrap;
}

/* one mask per character position, so a swap rolls in place instead of
   retypesetting the line */
.tagline-slot {
  display: inline-block;
  overflow: hidden;
  vertical-align: bottom;
  padding-bottom: 0.12em;
  margin-bottom: -0.12em;
}

.tagline-glyph {
  display: inline-block;
  will-change: transform;
}

@media (max-width: 640px) {
  .intro {
    padding: 5rem 1rem 2rem;
  }

  .tagline {
    white-space: normal;
  }
}
</style>
