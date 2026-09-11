<!-- LogoSlider.vue -->
<template>
  <div class="relative overflow-hidden bg-raised border-y border-edge py-12">
    <div class="max-w-4xl mx-auto px-4">
      <div class="w-full overflow-hidden">
        <!-- Animated Logo Container -->
        <div
            class="flex items-center gap-20 animate-slide"
            @mouseenter="pauseAnimation"
            @mouseleave="resumeAnimation"
        >
          <!-- First set of logos, then a duplicate set for seamless scrolling -->
          <div v-for="logo in duplicatedLogos" :key="logo.key" class="flex-shrink-0">
            <a
                :href="logo.url"
                class="transition-all duration-300"
                rel="noopener noreferrer"
                target="_blank"
            >
              <img
                  :alt="logo.name"
                  :src="logo.image"
                  class="h-8 w-auto object-contain"
              />
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import {computed} from 'vue';

// Organisation names, not translated.
const logos = [
  {id: 1, name: 'WAWA-X', image: '/icons/wawa-x.svg', url: 'https://www.wawa-x.com/'},
  {id: 2, name: 'MYWAWA', image: '/icons/mywawa.svg', url: 'https://www.mywawa.me/'},
  {id: 3, name: 'Tamkang University', image: '/icons/Tamkang_University_logo.svg.png', url: 'https://english.tku.edu.tw/'},
  {id: 4, name: 'BLCP Power', image: '/icons/blcp_power_limited_logo.jpg', url: 'https://www.blcp.co.th/'}
];

const duplicatedLogos = computed(() => [
  ...logos.map(logo => ({...logo, key: `a-${logo.id}`})),
  ...logos.map(logo => ({...logo, key: `b-${logo.id}`}))
]);

const setPlayState = (state) => {
  const slider = document.querySelector('.animate-slide');
  if (slider) slider.style.animationPlayState = state;
};

const pauseAnimation = () => setPlayState('paused');
const resumeAnimation = () => setPlayState('running');
</script>

<style scoped>
.animate-slide {
  animation: slide 30s linear infinite;
}

@keyframes slide {
  0% {
    transform: translateX(0);
  }
  100% {
    transform: translateX(-50%);
  }
}

/* Optional: Add responsive styles */
@media (max-width: 768px) {
  .animate-slide {
    animation-duration: 20s;
  }
}

@media (prefers-reduced-motion: reduce) {
  .animate-slide {
    animation: none;
  }
}
</style>
