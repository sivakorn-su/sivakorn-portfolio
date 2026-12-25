<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue';
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';

const bar = ref<HTMLElement | null>(null);
let ctx: gsap.Context | null = null;

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger);

  ctx = gsap.context(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    // scrubbed against the whole document: long research write-ups are easier
    // to commit to when you can see how much is left
    gsap.fromTo(bar.value, {scaleX: 0}, {
      scaleX: 1,
      ease: 'none',
      scrollTrigger: {
        trigger: document.documentElement,
        start: 'top top',
        end: 'bottom bottom',
        scrub: 0.3,
        invalidateOnRefresh: true
      }
    });
  });
});

onBeforeUnmount(() => ctx?.revert());
</script>

<template>
  <div aria-hidden="true" class="reading-progress">
    <div ref="bar" class="reading-progress__bar"></div>
  </div>
</template>

<style scoped>
.reading-progress {
  position: fixed;
  top: 4rem; /* sits directly under the fixed header */
  left: 0;
  right: 0;
  height: 3px;
  z-index: 60;
  pointer-events: none;
}

.reading-progress__bar {
  height: 100%;
  transform: scaleX(0);
  transform-origin: left center;
  background: linear-gradient(90deg, var(--accent-solid), var(--warn-solid));
}
</style>
