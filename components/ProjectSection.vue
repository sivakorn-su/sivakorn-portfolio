<script setup>
import {useRouter} from 'vue-router';
import {Swiper, SwiperSlide} from 'swiper/vue';
import {Autoplay, EffectCards, Pagination} from 'swiper/modules';
import 'swiper/css';
import 'swiper/css/effect-cards';
import 'swiper/css/pagination';

const router = useRouter();
const localePath = useLocalePath();

// The emoji lives on the project itself. It used to be looked up by the
// English title, which breaks the moment the title is translated.
const projects = [
  {
    id: 1,
    emoji: '🎙️',
    typeKey: 'projects.builtIn',
    date: '2025',
    titleKey: 'projects.meetingTranscription.title',
    descriptionKey: 'projects.meetingTranscription.description',
    tags: ['FastAPI', 'Python', 'Whisper', 'Vue.js', 'Laravel'],
    icon: '/icons/meeting-interview-svgrepo-com.svg',
    link: '/my-projects/meeting-transcription',
  },
  {
    id: 2,
    emoji: '🛒',
    typeKey: 'projects.builtIn',
    date: '2024',
    titleKey: 'projects.thaikk.title',
    descriptionKey: 'projects.thaikk.description',
    tags: ['PHP', 'Laravel', 'Vue.js', 'MySQL'],
    icon: '/project/THAI_KK.png',
    link: 'https://www.thaikk-shop.com/',
  },
  {
    id: 3,
    emoji: '🌤️',
    typeKey: 'projects.completeAt',
    date: 'Sep-2022',
    titleKey: 'projects.weather.title',
    descriptionKey: 'projects.weather.description',
    tags: ['ASP.Net MVC', 'Javascript', 'MSSQL', 'HTML', 'CSS'],
    icon: '/icons/blcp_power_limited_logo.jpg',
    link: '/my-projects/weather-report',
  },
  {
    id: 4,
    emoji: '🎌',
    typeKey: 'projects.completeAt',
    date: 'Dec-2022',
    titleKey: 'projects.japanese.title',
    descriptionKey: 'projects.japanese.description',
    tags: ['Python', 'Machine Learning', 'Dynamic Time Warping'],
    icon: '/icons/japan-svgrepo-com.svg',
    link: '/my-projects/comparison-of-japanese',
  }
];

const navigateToProject = (link) => {
  if (!link) return;

  if (link.startsWith('http')) {
    window.open(link, '_blank', 'noopener,noreferrer');
    return;
  }

  router.push(localePath(link));
};

const handleMouseMove = (e) => {
  const card = e.currentTarget;
  const rect = card.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;

  const centerX = rect.width / 2;
  const centerY = rect.height / 2;

  const rotateX = (y - centerY) / 20;
  const rotateY = -(x - centerX) / 20;

  card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.02, 1.02, 1.02)`;
};

const handleMouseLeave = (e) => {
  const card = e.currentTarget;
  card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)';
};
</script>

<template>
  <section class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 lg:py-20">
    <h2 class="text-4xl font-bold text-center mb-12 text-content">
      <span aria-hidden="true" class="mr-2">💼</span>{{ $t('projects.heading') }}
    </h2>

    <!-- Desktop View - Grid Layout -->
    <div class="hidden md:block">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div v-for="project in projects"
             :key="project.id"
             class="project-card bg-raised border border-edge rounded-xl p-6 relative overflow-hidden transition-all duration-300 transform-gpu hover:ring-2 hover:ring-accent shadow-lg cursor-pointer"
             @click="navigateToProject(project.link)"
             @mouseleave="handleMouseLeave"
             @mousemove="handleMouseMove">

          <div class="mb-12">
            <div class="flex items-center justify-between mb-2">
              <span class="text-sm text-content-subtle">{{ $t(project.typeKey) }} {{ project.date }}</span>
              <span aria-hidden="true" class="text-2xl">{{ project.emoji }}</span>
            </div>
            <h3 class="text-xl font-bold text-content mb-4">{{ $t(project.titleKey) }}</h3>
            <div class="flex flex-wrap gap-2">
              <span v-for="tag in project.tags"
                    :key="tag"
                    class="px-3 py-1 text-xs font-medium rounded-full bg-highlight text-highlight-content">
                {{ tag }}
              </span>
            </div>
          </div>

          <div class="flex items-center gap-3">
            <img :alt="$t(project.titleKey)" :src="project.icon" class="w-6 h-6"/>
            <div>
              <div class="text-content font-medium">{{ $t(project.titleKey) }}</div>
              <div class="text-sm text-content-subtle">{{ $t(project.descriptionKey) }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Mobile View - Swiper Cards -->
    <div class="md:hidden">
      <Swiper
          :autoplay="{
          delay: 3000,
          disableOnInteraction: false,
          pauseOnMouseEnter: true
        }"
          :effect="'cards'"
          :grab-cursor="true"
          :modules="[EffectCards, Autoplay, Pagination]"
          :pagination="{
          clickable: true,
          dynamicBullets: true
        }"
          class="mySwiper"
      >
        <SwiperSlide v-for="project in projects" :key="project.id" class="swiper-slide">
          <div class="project-card bg-raised border border-edge rounded-xl p-6 h-full"
               @click="navigateToProject(project.link)">
            <div class="mb-12">
              <div class="flex items-center justify-between mb-2">
                <span class="text-sm text-content-subtle">{{ $t(project.typeKey) }} {{ project.date }}</span>
                <span aria-hidden="true" class="text-2xl">{{ project.emoji }}</span>
              </div>
              <h3 class="text-xl font-bold text-content mb-4">{{ $t(project.titleKey) }}</h3>
              <div class="flex flex-wrap gap-2">
                <span v-for="tag in project.tags"
                      :key="tag"
                      class="px-3 py-1 text-xs font-medium rounded-full bg-highlight text-highlight-content">
                  {{ tag }}
                </span>
              </div>
            </div>

            <div class="flex items-center gap-3">
              <img :alt="$t(project.titleKey)" :src="project.icon" class="w-6 h-6"/>
              <div>
                <div class="text-content font-medium">{{ $t(project.titleKey) }}</div>
                <div class="text-sm text-content-subtle">{{ $t(project.descriptionKey) }}</div>
              </div>
            </div>
          </div>
        </SwiperSlide>
      </Swiper>
    </div>

    <div class="text-center mt-12">
      <NuxtLink
          :to="localePath('/projects')"
          class="px-6 py-3 rounded-full bg-raised border border-edge text-content shadow-sm hover:shadow-md transition-shadow inline-block">
        {{ $t('projects.more') }}
      </NuxtLink>
    </div>
  </section>
</template>

<style scoped>
.project-card {
  transition: transform 0.2s ease-out;
  transform-style: preserve-3d;
  will-change: transform;
}

.mySwiper {
  width: 100%;
  max-width: 340px;
  margin: 0 auto;
  padding-top: 20px;
  padding-bottom: 50px;
}

.swiper-slide {
  background-position: center;
  background-size: cover;
  min-height: 400px;
}

:deep(.swiper-pagination-bullet) {
  background-color: rgb(var(--c-content-subtle));
}

:deep(.swiper-pagination-bullet-active) {
  background-color: rgb(var(--c-accent));
}
</style>
