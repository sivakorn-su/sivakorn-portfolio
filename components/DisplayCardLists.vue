<script lang="ts" setup>
// Import Swiper styles
import 'swiper/css';
import 'swiper/css/navigation';
import 'swiper/css/pagination';
// Import required Swiper modules
import {Autoplay, EffectCards, Pagination} from 'swiper/modules';
import {Swiper, SwiperSlide} from "swiper/vue";

const swiperModules = [Pagination, EffectCards, Autoplay];

// Decorative photos; the alt text is generated from the heading rather than
// describing unrelated screens, which is what the old hardcoded values did.
const hobby = ['/hobby/hobby1.jpg', '/hobby/hobby2.jpg', '/hobby/hobby3.jpg', '/hobby/hobby4.jpg', '/hobby/hobby5.jpg'];
const hobby2 = ['/hobby/hobby6.jpg', '/hobby/hobby7.jpg', '/hobby/hobby8.jpg', '/hobby/hobby9.jpg', '/hobby/hobby10.jpg'];
</script>

<template>
  <div class="max-w-7xl mx-auto px-6 text-content justify-center items-center">
    <div class="py-16">
      <!-- Header Section with Animated Emojis -->
      <h1 class="text-4xl md:text-5xl font-medium leading-tight mb-12 text-center animate-bounce">
        <span aria-hidden="true">🎨</span> {{ $t('hobbies.heading') }} <span aria-hidden="true">🎯</span>
      </h1>

      <!-- Carousel Container with improved spacing -->
      <div class="flex flex-col md:flex-row justify-center items-center gap-8 px-4 md:px-10">
        <!-- First Swiper -->
        <div class="w-full md:w-1/2 max-w-sm">
          <Swiper
              :autoplay="{
                delay: 2000,
                disableOnInteraction: false,
                pauseOnMouseEnter: true
              }"
              :effect="'cards'"
              :grab-cursor="true"
              :modules="swiperModules"
              class="mySwiper"
          >
            <SwiperSlide
                v-for="(src, index) in hobby"
                :key="index"
                class="swiper-slide relative"
            >
              <img
                  :alt="$t('hobbies.heading')"
                  :src="src"
                  class="w-full h-full object-cover rounded-lg shadow-lg"
              >
            </SwiperSlide>
          </Swiper>
        </div>

        <!-- Second Swiper with different delay -->
        <div class="w-full md:w-1/2 max-w-sm mt-8 md:mt-0">
          <Swiper
              :autoplay="{
                delay: 2500,
                disableOnInteraction: false,
                pauseOnMouseEnter: true
              }"
              :effect="'cards'"
              :grab-cursor="true"
              :modules="swiperModules"
              class="mySwiper"
          >
            <SwiperSlide
                v-for="(src, index) in hobby2"
                :key="index"
                class="swiper-slide relative"
            >
              <img
                  :alt="$t('hobbies.heading')"
                  :src="src"
                  class="w-full h-full object-cover rounded-lg shadow-lg"
              >
            </SwiperSlide>
          </Swiper>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.mySwiper {
  padding: 1rem;
}

.swiper-slide {
  transition: transform 0.3s ease;
}

.swiper-slide:hover {
  transform: scale(1.02);
}

@media (prefers-reduced-motion: reduce) {
  .animate-bounce {
    animation: none;
  }
}
</style>
