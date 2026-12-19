<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * Soft colour fields behind a long page that drift at different speeds as it
 * scrolls, so the content reads as sitting in front of something rather than
 * printed on a flat sheet. Purely decorative and skipped for reduced motion.
 */

type Blob = { top: string; left: string; size: number; color: string; speed: number }

const props = defineProps<{ blobs: Blob[] }>()

const root = ref<HTMLElement | null>(null)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return
    mm = gsap.matchMedia()
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      const page = el.parentElement ?? el
      el.querySelectorAll<HTMLElement>('.pb__blob').forEach((b, i) => {
        gsap.to(b, {
          y: () => props.blobs[i].speed * window.innerHeight,
          rotate: props.blobs[i].speed * 60,
          ease: 'none',
          scrollTrigger: {trigger: page, start: 'top top', end: 'bottom bottom', scrub: 1, invalidateOnRefresh: true}
        })
      })
    })
  }, 0)
})

onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
  mm?.revert()
})
</script>

<template>
  <div ref="root" aria-hidden="true" class="pb">
    <span v-for="(b, i) in props.blobs" :key="i" class="pb__blob"
          :style="{ top: b.top, left: b.left, width: b.size + 'px', height: b.size + 'px', background: b.color }"/>
  </div>
</template>

<style scoped>
.pb {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
  z-index: 0;
}

.pb__blob {
  position: absolute;
  border-radius: 42% 58% 61% 39% / 45% 38% 62% 55%;
  filter: blur(60px);
  opacity: 0.35;
  will-change: transform;
}
</style>
