<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'
import {MorphSVGPlugin} from 'gsap/MorphSVGPlugin'

const {t} = useI18n()

/**
 * The end of the page, announced rather than just arrived at.
 *
 * Straight from GSAP's bouncy-footer demo: the curve starts bowed downward and
 * morphs flat on an elastic ease as the footer enters. What makes it feel like
 * a physical thing is that the ease is not fixed — `self.getVelocity()` reports
 * how fast the reader was travelling when they hit it, and that number tunes the
 * elastic's amplitude and period. Arrive gently and it settles; slam into the
 * bottom of the page and it wobbles.
 */

const DOWN = 'M0-0.3C0-0.3,464,156,1139,156S2278-0.3,2278-0.3V683H0V-0.3z'
const FLAT = 'M0-0.3C0-0.3,464,0,1139,0s1139-0.3,1139-0.3V683H0V-0.3z'

const links = [
  {label: 'GitHub', href: 'https://github.com/sivakorn-su'},
  {label: 'LinkedIn', href: 'https://linkedin.com/in/sivakorn-suttisom'},
  {label: t('footer.email'), href: 'mailto:sutitsom@gmail.com'}
]

const year = new Date().getFullYear()

const root = ref<HTMLElement | null>(null)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger, MorphSVGPlugin)

  // ScrollSmoother does not exist during a child's own onMounted, and this
  // trigger measures against a page whose pinned sections add their spacers then
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return

    mm = gsap.matchMedia()

    mm.add('(prefers-reduced-motion: no-preference)', () => {
      const path = el.querySelector<SVGPathElement>('.sf__path')!
      gsap.set(path, {morphSVG: DOWN})

      const trigger = ScrollTrigger.create({
        trigger: el,
        start: 'top bottom',
        onEnter: (self) => {
          // how hard the reader hit the bottom decides how much it wobbles
          const variation = self.getVelocity() / 10000

          gsap.fromTo(path, {morphSVG: DOWN}, {
            duration: 2,
            morphSVG: FLAT,
            ease: `elastic.out(${1 + variation}, ${1 - variation})`,
            overwrite: true
          })
        },
        onLeaveBack: () => {
          gsap.to(path, {duration: 0.5, morphSVG: DOWN, ease: 'power2.inOut', overwrite: true})
        }
      })

      setTimeout(() => ScrollTrigger.refresh(), 0)

      return () => {
        trigger.kill()
        gsap.set(path, {clearProps: 'all'})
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
  <footer ref="root" class="sf">
    <div aria-hidden="true" class="sf__curve">
      <svg class="sf__svg" preserveAspectRatio="none" viewBox="0 0 2278 683" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="sf-grad" gradientUnits="userSpaceOnUse" x1="0" x2="2278" y1="0" y2="683">
            <stop class="sf-s-a" offset="0.2"/>
            <stop class="sf-s-b" offset="0.8"/>
          </linearGradient>
        </defs>
        <path
            class="sf__path"
            d="M0-0.3C0-0.3,464,0,1139,0s1139-0.3,1139-0.3V683H0V-0.3z"
            fill="url(#sf-grad)"
        />
      </svg>
    </div>

    <div class="sf__inner">
      <p class="sf__name">{{ t('footer.name') }}</p>
      <p class="sf__role">{{ t('footer.role') }}</p>

      <ul class="sf__links">
        <li v-for="link in links" :key="link.label">
          <a :href="link.href" rel="noopener noreferrer" target="_blank">{{ link.label }}</a>
        </li>
      </ul>

      <p class="sf__fine">© {{ year }} · {{ t('footer.builtWith') }}</p>
    </div>
  </footer>
</template>

<style scoped>
.sf {
  position: relative;
  margin-top: 6rem;
  color: var(--ink-2);
}

/* the curve is its own layer so the morph can overshoot above the footer's own
   box without the text moving with it */
.sf__curve {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  top: -6rem;
  overflow: hidden;
  pointer-events: none;
}

.sf__svg {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}

.sf__inner {
  position: relative;
  z-index: 1;
  max-width: 64rem;
  margin: 0 auto;
  padding: 5rem 1.5rem 3.5rem;
  text-align: center;
}

.sf__name {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--ink);
}

.sf__role {
  margin: 0.3rem 0 0;
  font-size: 0.9rem;
  color: var(--ink-muted);
}

.sf__links {
  display: flex;
  justify-content: center;
  gap: 1.6rem;
  list-style: none;
  margin: 1.6rem 0 0;
  padding: 0;
}

.sf__links a {
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--ink);
  border-bottom: 2px solid rgb(var(--c-ink) / 0.25);
  padding-bottom: 0.1rem;
  transition: border-color 0.25s ease;
}

.sf__links a:hover {
  border-bottom-color: var(--ink);
}

.sf__fine {
  margin: 2.5rem 0 0;
  font-size: 0.78rem;
  color: rgb(var(--c-ink-2) / 0.7);
}

@media (max-width: 640px) {
  .sf__links {
    gap: 1.1rem;
    flex-wrap: wrap;
  }

  .sf__inner {
    padding: 4rem 1.25rem 3rem;
  }
}

.sf-s-a { stop-color: var(--accent-dim); }
.sf-s-b { stop-color: var(--warn-solid); }
</style>
