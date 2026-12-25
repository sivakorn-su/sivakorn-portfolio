<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * A pinned walkthrough: the section holds still while the reader scrolls, and
 * the scroll itself steps through the pipeline. The rail on the left lights the
 * current stop and fills as it goes; the panel on the right swaps to that
 * stop's artifact and writes it out line by line, so each step is shown as the
 * thing it actually produces rather than described.
 *
 * Below 1000px, or with reduced motion, it is simply a list.
 */

type Step = { tag: string; title: string; body: string; file: string; lines: string[] }

const props = defineProps<{ steps: Step[]; hint?: string }>()

const root = ref<HTMLElement | null>(null)
const active = ref(0)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)

  // deferred a tick, like the other pinned pieces, so the pin is measured after
  // ScrollSmoother has wrapped the page
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return
    mm = gsap.matchMedia()

    mm.add('(min-width: 1000px) and (prefers-reduced-motion: no-preference)', () => {
      el.classList.add('is-scrubbed')
      const stage = el.querySelector<HTMLElement>('.ss__stage')!
      const panes = gsap.utils.toArray<HTMLElement>('.ss__pane', el)
      const fill = el.querySelector<HTMLElement>('.ss__fill')!
      const n = panes.length

      gsap.set(panes, {autoAlpha: 0, y: 40})
      gsap.set(panes[0], {autoAlpha: 1, y: 0})
      panes.forEach(p => gsap.set(p.querySelectorAll('.ss__line'), {autoAlpha: 0, x: -14}))

      const tl = gsap.timeline({
        defaults: {ease: 'power2.out'},
        scrollTrigger: {
          trigger: stage,
          pin: true,
          pinType: 'transform',
          scrub: 0.6,
          start: 'center center',
          end: () => '+=' + n * window.innerHeight * 0.75,
          invalidateOnRefresh: true,
          onUpdate: (self) => {
            active.value = Math.min(n - 1, Math.floor(self.progress * n))
            gsap.set(fill, {scaleY: self.progress})
          }
        }
      })

      panes.forEach((pane, i) => {
        if (i > 0) {
          tl.to(panes[i - 1], {autoAlpha: 0, y: -40, duration: 0.3}, `s${i}`)
          tl.fromTo(pane, {autoAlpha: 0, y: 40}, {autoAlpha: 1, y: 0, duration: 0.3}, `s${i}`)
        }
        tl.to(pane.querySelectorAll('.ss__line'), {autoAlpha: 1, x: 0, duration: 0.18, stagger: 0.07})
        tl.to({}, {duration: 0.35})
      })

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
  <div ref="root" class="ss">
    <p class="ss__hint">{{ hint ?? 'Scroll to step through it' }}</p>
    <div class="ss__stage">
      <div class="ss__rail" role="list">
        <span class="ss__track"><span class="ss__fill"/></span>
        <div v-for="(s, i) in props.steps" role="listitem" :key="s.title" :class="['ss__stop', {'is-active': i === active, 'is-done': i < active}]">
          <span class="ss__dot">{{ i + 1 }}</span>
          <span class="ss__stop-text">
            <span class="ss__stop-tag">{{ s.tag }}</span>
            <span class="ss__stop-title">{{ s.title }}</span>
          </span>
        </div>
      </div>

      <div class="ss__panes">
        <article v-for="(s, i) in props.steps" :key="s.title" class="ss__pane">
          <p class="ss__pane-tag">Step {{ i + 1 }} · {{ s.tag }}</p>
          <h3 class="ss__pane-title">{{ s.title }}</h3>
          <p class="ss__pane-body">{{ s.body }}</p>
          <div class="ss__code">
            <div class="ss__code-bar">
              <span class="ss__code-dot"/><span class="ss__code-dot"/><span class="ss__code-dot"/>
              <span class="ss__code-file">{{ s.file }}</span>
            </div>
            <pre><code><span v-for="(l, li) in s.lines" :key="li" class="ss__line">{{ l }}</span></code></pre>
          </div>
        </article>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ss__hint {
  display: none;
  font-size: 0.8rem;
  color: var(--ink-faint);
  margin-bottom: 0.75rem;
}

.ss__rail {
  display: none;
}

.ss__panes {
  display: grid;
  /* long sample lines scroll inside their own box instead of widening the card */
  grid-template-columns: minmax(0, 1fr);
  gap: 1.25rem;
}

.ss__pane {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.ss__pane-tag {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--accent-link);
  letter-spacing: 0.04em;
  text-transform: uppercase;
  margin-bottom: 0.4rem;
}

.ss__pane-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 0.5rem;
}

.ss__pane-body {
  font-size: 0.95rem;
  line-height: 1.65;
  color: var(--ink-muted);
  margin-bottom: 1rem;
}

.ss__code {
  background: #0f172a;
  border-radius: 0.6rem;
  overflow: hidden;
}

.ss__code-bar {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.5rem 0.75rem;
  background: #1e293b;
}

.ss__code-dot {
  width: 0.55rem;
  height: 0.55rem;
  border-radius: 999px;
  background: #475569;
}

.ss__code-file {
  margin-left: 0.5rem;
  font-size: 0.72rem;
  color: #cbd5e1;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.ss__code pre {
  margin: 0;
  padding: 0.85rem 1rem;
  overflow-x: auto;
  font-size: 0.78rem;
  line-height: 1.65;
  color: #e2e8f0;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

.ss__line {
  display: block;
  white-space: pre;
  min-height: 1.3em;
}

/* desktop: pinned two-column stage, panes stacked on top of each other */
.ss.is-scrubbed .ss__hint {
  display: block;
}

.ss.is-scrubbed .ss__stage {
  display: grid;
  grid-template-columns: 17rem 1fr;
  gap: 2rem;
  height: min(78vh, 640px);
  align-items: center;
}

.ss.is-scrubbed .ss__rail {
  display: block;
  position: relative;
  padding-left: 0.25rem;
}

.ss__track {
  position: absolute;
  left: 1.05rem;
  top: 0.9rem;
  bottom: 0.9rem;
  width: 2px;
  background: var(--border);
}

.ss__fill {
  position: absolute;
  inset: 0;
  background: #7c3aed;
  transform-origin: top center;
  transform: scaleY(0);
}

.ss__stop {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.55rem 0;
  opacity: 0.45;
  transition: opacity 0.3s, transform 0.3s;
}

.ss__stop.is-done {
  opacity: 0.75;
}

.ss__stop.is-active {
  opacity: 1;
  transform: translateX(6px);
}

.ss__dot {
  position: relative;
  z-index: 1;
  flex: none;
  width: 1.65rem;
  height: 1.65rem;
  border-radius: 999px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: 700;
  background: var(--surface);
  border: 2px solid var(--border-strong);
  color: var(--ink-dim);
  transition: background 0.3s, border-color 0.3s, color 0.3s, box-shadow 0.3s;
}

.ss__stop.is-done .ss__dot {
  border-color: var(--accent-link);
  color: var(--accent-link);
}

.ss__stop.is-active .ss__dot {
  background: #7c3aed;
  border-color: #7c3aed;
  color: #fff;
  box-shadow: 0 0 0 6px rgba(124, 58, 237, 0.15);
}

.ss__stop-text {
  display: flex;
  flex-direction: column;
}

.ss__stop-tag {
  font-size: 0.68rem;
  color: var(--ink-faint);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.ss__stop-title {
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--ink);
}

.ss.is-scrubbed .ss__panes {
  position: relative;
  display: block;
  height: 100%;
}

.ss.is-scrubbed .ss__pane {
  position: absolute;
  inset: 0;
  margin: auto 0;
  height: fit-content;
  box-shadow: 0 24px 48px -24px rgba(76, 29, 149, 0.35);
}
</style>
