<script lang="ts" setup>
import {onMounted} from 'vue'
import gsap from 'gsap'

onMounted(() => {
  // Animate the circle moving to the right
  gsap.to(".circle", {
    x: 600,
    duration: 1,
    rotation: 360,
    ease: "power2.out"
  });

  // Animate the text fading in
  gsap.from(".name-text", {
    y: 50,
    opacity: 0,
    stagger: 0.2,
    duration: 1,
    ease: "power2.out"
  });
});
</script>

<template>
  <div class="justify-center items-center container mt-24 px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto mb-20">
    <div class="px-10 text-content">
      <h1 class="name-text text-6xl md:text-9xl">Sivakorn</h1>
      <h1 class="mx-6 md:mx-10 name-text text-6xl md:text-9xl">Suttisom</h1>
      <div class="name-text underline">{{ $t('intro.role') }}</div>
    </div>
    <svg
        class="circle text-amber-500 dark:text-amber-400"
        height="400"
        viewBox="0 0 400 400"
        width="400"
        xmlns="http://www.w3.org/2000/svg"
    >
      <circle
          cx="125"
          cy="125"
          fill="currentColor"
          r="125"
      />
    </svg>
  </div>
</template>

<style scoped>
.container {
  position: relative;
  overflow: hidden;
}

.circle {
  position: absolute;
  top: 0;
  left: 0; /* Start off-screen */
}
</style>
