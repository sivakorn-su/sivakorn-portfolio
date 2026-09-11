<script lang="ts" setup>
import {Swiper, SwiperSlide} from 'swiper/vue';
import 'swiper/css';
import 'swiper/css/navigation';
import 'swiper/css/pagination';
import {Autoplay, EffectCards, Pagination} from 'swiper/modules';

const {t, tm, rt} = useI18n()

const swiperModules = [Pagination, EffectCards, Autoplay];

const userDashboardImages = [
  '/my-project/user-dashbord.png',
  '/my-project/user-booking.png',
  '/my-project/calendar.png'
];

const benefitEmojis = ['⚡', '🎯', '⚡']
const techEmojis = ['🎨', '💅', '⚡', '🛠️', '💾']
const adminEmojis = ['📊', '👥', '📅', '🔧', '📆']
const userEmojis = ['📅', '👤', '📝', '🔧']

const list = (key: string) => computed(() =>
    (tm(key) as unknown[]).map(entry => rt(entry as string))
)

const benefits = list('detail.meetingRoom.benefits')
const tech = list('detail.meetingRoom.tech')
const adminResp = list('detail.meetingRoom.adminResp')
const userFeatures = list('detail.meetingRoom.userFeatures')
</script>

<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto my-auto py-4 sm:py-6 lg:py-24">
    <img :alt="t('detail.meetingRoom.title')" class="w-full mb-10 rounded-lg" src="/my-project/meeting-room.png">

    <!-- Main Features Section -->
    <section class="py-12">
      <h1 class="text-3xl font-bold text-accent mb-8">
        <span aria-hidden="true" class="heading-emoji">🏢</span> {{ $t('detail.meetingRoom.title') }}
      </h1>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
        <!-- Left Column: Why develop application -->
        <div class="bg-raised border border-edge p-6 rounded-lg shadow-md">
          <h2 class="text-2xl font-semibold mb-6 text-content">
            <span aria-hidden="true" class="heading-emoji">🎯</span> {{ $t('detail.meetingRoom.benefitsTitle') }}
          </h2>
          <ul class="space-y-4">
            <li v-for="(benefit, index) in benefits" :key="index"
                class="flex items-start hover:bg-muted p-2 rounded-md transition-transform">
              <div aria-hidden="true" class="emoji-wrapper">{{ benefitEmojis[index] }}</div>
              <p class="flex-1 text-content-muted">{{ benefit }}</p>
            </li>
          </ul>
        </div>

        <!-- Right Column: Technologies -->
        <div class="bg-raised border border-edge p-6 rounded-lg shadow-md">
          <h2 class="text-2xl font-semibold mb-6 text-content">
            <span aria-hidden="true" class="heading-emoji">⚙️</span> {{ $t('detail.techStack') }}
          </h2>
          <ul class="space-y-4">
            <li v-for="(item, index) in tech" :key="index"
                class="flex items-center hover:bg-muted p-2 rounded-md transition-transform">
              <div aria-hidden="true" class="emoji-wrapper">{{ techEmojis[index] }}</div>
              <p class="flex-1 text-content-muted">{{ item }}</p>
            </li>
          </ul>
        </div>
      </div>
    </section>

    <!-- Admin Section -->
    <section class="bg-raised border border-edge p-6 rounded-lg mt-8">
      <h2 class="text-3xl font-bold text-accent mb-6">
        <span aria-hidden="true" class="heading-emoji">👨‍💼</span> {{ $t('detail.meetingRoom.adminTitle') }}
      </h2>
      <img :alt="t('detail.meetingRoom.adminTitle')" class="w-full rounded-lg shadow-md mb-6"
           src="/my-project/admin-dashbord.png">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 rounded-lg shadow-md px-6 py-6">
        <h3 class="text-xl font-semibold mb-4 text-content">
          <span aria-hidden="true" class="heading-emoji">🎯</span> {{ $t('detail.meetingRoom.adminRespTitle') }}
        </h3>
        <ul class="space-y-3 text-content-muted">
          <li v-for="(item, index) in adminResp" :key="index" class="flex items-center">
            <span aria-hidden="true" class="emoji-wrapper">{{ adminEmojis[index] }}</span>
            <span>{{ item }}</span>
          </li>
        </ul>
      </div>
    </section>

    <!-- User Section -->
    <section class="bg-raised border border-edge p-6 rounded-lg mt-8">
      <h2 class="text-3xl font-bold text-accent mb-6">
        <span aria-hidden="true" class="heading-emoji">👤</span> {{ $t('detail.meetingRoom.userTitle') }}
      </h2>
      <div class="space-y-6 py-6">
        <Swiper
            :autoplay="{
          delay: 1000,
          disableOnInteraction: false,
          pauseOnMouseEnter: true
        }"
            :effect="'cards'"
            :grab-cursor="true"
            :modules="swiperModules"
            class="w-full max-w-2xl mx-auto mySwiper"
        >
          <SwiperSlide v-for="(src, index) in userDashboardImages" :key="index" class="swiper-slide">
            <img
                :alt="t('detail.meetingRoom.userTitle')"
                :src="src"
                class="w-full h-full object-cover rounded-lg shadow-md"
            >
          </SwiperSlide>
        </Swiper>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6 rounded-lg shadow-md px-6 py-6">
        <h3 class="text-xl font-semibold mb-4 text-content">
          <span aria-hidden="true" class="heading-emoji">🎯</span> {{ $t('detail.meetingRoom.userFeaturesTitle') }}
        </h3>
        <ul class="space-y-3 text-content-muted">
          <li v-for="(item, index) in userFeatures" :key="index" class="flex items-center">
            <span aria-hidden="true" class="emoji-wrapper">{{ userEmojis[index] }}</span>
            <span>{{ item }}</span>
          </li>
        </ul>
      </div>
    </section>
  </div>
</template>

<style scoped>
.emoji-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 2.5rem;
  min-width: 2.5rem;
  margin-right: 1rem;
  font-size: 1.25rem;
}

.heading-emoji {
  display: inline-block;
  margin-right: 0.5rem;
}

h1, h2, h3 {
  letter-spacing: 0.05em;
}
</style>
