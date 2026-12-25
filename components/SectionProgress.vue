<script lang="ts" setup>
import {nextTick, onBeforeUnmount, onMounted, ref, watch} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * A standing marker of where in the page you are, for a page long enough that
 * two of its sections pin for several screens each and it stops being obvious.
 *
 * Same shape as GSAP's lateral pin indicator demo: a list of the stops, the
 * current one lit, and a rule beside it whose fill is scrubbed against the
 * whole article rather than against any one section.
 *
 * Teleported to the body on purpose. ScrollSmoother transforms #smooth-content,
 * and position: fixed inside a transformed ancestor anchors to the ancestor
 * instead of the viewport — the same reason the header and footer sit outside
 * it in layouts/default.vue.
 */

type Section = { el: HTMLElement; label: string }

let sections: Section[] = []

/** the rail shows each section's own label, which changes with the language —
 *  so it is read back off the DOM rather than captured once at mount */
const readLabels = () => {
  items.value = sections.map(s => ({label: s.el.dataset.flowSection ?? ''}))
}

const items = ref<{ label: string }[]>([])
const active = ref(0)

let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

const {locale} = useI18n()
watch(locale, () => nextTick(readLabels))

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)

  // the sections this tracks are pinned by components that mount alongside it,
  // and their pin-spacers change the page height; measure after they exist
  timer = setTimeout(async () => {
    const found: Section[] = gsap.utils
        .toArray<HTMLElement>('[data-flow-section]')
        .map(el => ({el, label: el.dataset.flowSection ?? ''}))
        .filter(s => s.label)

    if (found.length < 2) return
    sections = found
    readLabels()

    // the rule and the list only exist once Vue has rendered them; without this
    // the selector below matches nothing and the fill never moves
    await nextTick()

    mm = gsap.matchMedia()

    mm.add('(min-width: 1180px)', () => {
      const reduced = !window.matchMedia('(prefers-reduced-motion: no-preference)').matches
      const fill = document.querySelector<HTMLElement>('.secp__fill')

      /**
       * Read live rects on every update rather than trusting positions measured
       * once. Sections on these pages sit above components that pin, and a
       * pin-spacer appearing after this ran leaves any cached start and end
       * pointing at the wrong place. A rect read now cannot go stale.
       */
      const pick = () => {
        const line = window.innerHeight * 0.45

        let idx = 0
        found.forEach((section, i) => {
          if (section.el.getBoundingClientRect().top <= line) idx = i
        })
        active.value = idx

        if (reduced || !fill) return
        const first = found[0].el.getBoundingClientRect().top
        const last = found[found.length - 1].el.getBoundingClientRect().bottom
        const span = last - first
        gsap.set(fill, {
          scaleY: span > 0 ? gsap.utils.clamp(0, 1, (line - first) / span) : 0,
          transformOrigin: 'top center'
        })
      }

      const watcher = ScrollTrigger.create({
        trigger: found[0].el,
        start: 'top bottom',
        endTrigger: found[found.length - 1].el,
        end: 'bottom top',
        onUpdate: pick,
        onRefresh: pick
      })

      pick()

      return () => watcher.kill()
    })

    setTimeout(() => ScrollTrigger.refresh(), 0)
  }, 0)
})

onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
  mm?.revert()
  mm = null
})
</script>

<template>
  <Teleport to="body">
    <nav v-if="items.length" aria-label="Sections on this page" class="secp">
      <span aria-hidden="true" class="secp__rule">
        <span class="secp__fill"></span>
      </span>
      <ol class="secp__list">
        <li
            v-for="(item, i) in items"
            :key="item.label"
            :class="['secp__item', { 'is-on': i === active, 'is-done': i < active }]"
        >
          <span :title="item.label" class="secp__dot"></span>
          <span class="secp__tip">{{ item.label }}</span>
        </li>
      </ol>
    </nav>
  </Teleport>
</template>

<style scoped>
/* deliberately narrow. Page content here runs close to the full viewport width,
   so a rail carrying five labels collided with it on every wide screen; the dots
   say how far along you are, and the name of a section is a hover away. */
.secp {
  position: fixed;
  left: 1.1rem;
  top: 50%;
  transform: translateY(-50%);
  z-index: 40;
  display: flex;
  gap: 0.55rem;
  padding: 0.7rem 0.5rem;
  border-radius: 999px;
  background: rgb(var(--c-surface) / 0.72);
  backdrop-filter: blur(6px);
  border: 1px solid rgb(var(--c-ink) / 0.06);
  box-shadow: 0 14px 34px -30px rgb(var(--c-ink) / 0.5);
}

@media (max-width: 1179px) {
  .secp {
    display: none;
  }
}

.secp__rule {
  position: relative;
  width: 2px;
  border-radius: 999px;
  background: var(--accent-line-soft);
  flex: 0 0 2px;
}

.secp__fill {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  background: linear-gradient(var(--accent-solid), var(--warn-solid));
  transform-origin: top center;
}

.secp__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.secp__item {
  position: relative;
  display: flex;
  align-items: center;
}

.secp__dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: var(--border-strong);
  transform: scale(0.85);
  transition: transform 0.35s ease, background-color 0.35s ease;
  cursor: default;
}

.secp__item.is-done .secp__dot {
  background: var(--accent-dim);
}

.secp__item.is-on .secp__dot {
  background: var(--accent-link);
  transform: scale(1.45);
}

/* the name appears on hover rather than on the active stop: shown automatically
   it would reach back across the content this rail was narrowed to avoid */
.secp__tip {
  position: absolute;
  left: 1.1rem;
  white-space: nowrap;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--ink);
  background: rgb(var(--c-surface) / 0.92);
  border: 1px solid rgb(var(--c-ink) / 0.06);
  border-radius: 999px;
  padding: 0.2rem 0.6rem;
  opacity: 0;
  transform: translateX(-4px);
  transition: opacity 0.3s ease, transform 0.3s ease;
  pointer-events: none;
}

.secp__item:hover .secp__tip {
  opacity: 1;
  transform: translateX(0);
}
</style>
