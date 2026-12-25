<script setup>
import {computed,onBeforeUnmount, onMounted, ref} from 'vue';
import {useRouter} from 'vue-router';
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import {Swiper, SwiperSlide} from 'swiper/vue';
import {Autoplay, EffectCards, Pagination} from 'swiper/modules';
import 'swiper/css';
import 'swiper/css/effect-cards';
import 'swiper/css/pagination';

const router = useRouter();
const cards = ref([]);

const stage = ref(null);
const track = ref(null);
let mm = null;

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger);

  // desktop only: the mobile branch keeps its swipeable card deck, and pinning
  // a section hijacks the scroll in a way that fights a thumb
  mm = gsap.matchMedia();
  mm.add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
    const el = track.value;
    if (!el) return;

    // recomputed on every refresh so a resize re-measures instead of drifting
    const distance = () => Math.max(0, el.scrollWidth - el.parentElement.clientWidth);

    const scrollTween = gsap.to(el, {
      x: () => -distance(),
      ease: 'none',
      scrollTrigger: {
        trigger: stage.value,
        pin: true,
        pinType: 'transform',
        scrub: 0.8,
        start: 'top top',
        end: () => '+=' + distance(),
        invalidateOnRefresh: true,
        anticipatePin: 1
      }
    });

    // containerAnimation: each card carries its own trigger pointed at the track
    // tween rather than at the window, so it animates on its horizontal position
    // — when it arrives, rather than when the page reaches some offset
    gsap.utils.toArray('.hp-card', el).forEach((card) => {
      gsap.from(card, {
        yPercent: 14,
        rotate: 1.5,
        autoAlpha: 0,
        ease: 'power2.out',
        scrollTrigger: {
          trigger: card,
          containerAnimation: scrollTween,
          start: 'left 96%',
          end: 'left 58%',
          scrub: 1
        }
      });
    });
  });
});

onBeforeUnmount(() => mm?.revert());

// Project emoji mapping
const projectEmojis = {
  'Meeting Transcription & Speaker Diarization System': '🎙️',
  'Thaikk-Shop E-Commerce Platform': '🛒',
  'Weather Report': '🌤️',
  'Comparison of Japanese sounds using dynamic time warping': '🎌'
};

const {tm, t} = useI18n()

/**
 * Project titles and tags are proper names and stay as they are; the one-line
 * description and the "Built in / Complete at" preamble are prose and do not.
 */
const PROJECT_SHAPE = [
  {id: 1, date: '2025', title: 'Meeting Transcription & Speaker Diarization System',
   tags: ['FastAPI', 'Python', 'Whisper', 'Vue.js', 'Laravel'],
   icon: '/icons/meeting-interview-svgrepo-com.svg', link: '/my-projects/meeting-transcription'},
  {id: 2, date: '2024', title: 'Thaikk-Shop E-Commerce Platform',
   tags: ['PHP', 'Laravel', 'Vue.js', 'MySQL'],
   icon: '/project/THAI_KK.png', link: 'https://www.thaikk-shop.com/'},
  {id: 3, date: 'Sep-2022', title: 'Weather Report',
   tags: ['ASP.Net MVC', 'Javascript', 'MSSQL', 'HTML', 'CSS'],
   icon: '/icons/blcp_power_limited_logo.jpg', link: '/my-projects/weather-report'},
  {id: 4, date: 'Dec-2022', title: 'Comparison of Japanese sounds using dynamic time warping',
   tags: ['Python', 'Machine Learning', 'Dynamic Time Warping'],
   icon: '/icons/japan-svgrepo-com.svg', link: '/my-projects/comparison-of-japanese'}
]

const copy = tm({
  en: {
    builtIn: 'Built in',
    completeAt: 'Complete at',
    descriptions: ['AI transcription platform', 'Production e-commerce website', 'Project Intern', 'Speech research project']
  },
  th: {
    builtIn: 'สร้างเมื่อ',
    completeAt: 'ทำเสร็จที่',
    descriptions: ['แพลตฟอร์มถอดเสียงด้วย AI', 'เว็บอีคอมเมิร์ซที่ใช้งานจริง', 'โปรเจกต์ฝึกงาน', 'งานวิจัยด้านเสียงพูด']
  }
})

const TYPE_KEY = ['builtIn', 'builtIn', 'completeAt', 'completeAt']

const projects = computed(() => PROJECT_SHAPE.map((p, i) => ({
  ...p,
  type: copy.value[TYPE_KEY[i]],
  description: copy.value.descriptions[i]
})))

const navigateToProject = (link) => {
  if (link) {
    if (link.startsWith('http')) {
      window.open(link, '_blank', 'noopener,noreferrer');
      return;
    }

    router.push(link);
  }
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
    <!-- Desktop View - pinned, scroll-driven horizontal track -->
    <div ref="stage" class="hidden md:flex hp-stage items-center">
      <div class="w-full">
        <div class="flex items-baseline justify-between mb-10">
          <h2 class="text-4xl font-bold">
            <span aria-hidden="true" class="mr-2">💼</span>{{ t('common.myProjects') }}
          </h2>
          <p class="hp-hint text-sm text-ink-faint">{{ t('common.scrollHintShort') }}</p>
        </div>

        <div class="hp-viewport">
          <div ref="track" class="hp-track">
            <div v-for="project in projects"
                 :key="project.id"
                 ref="cards"
                 class="hp-card project-card bg-surface rounded-xl p-6 relative overflow-hidden transition-all duration-300 transform-gpu hover:ring-2 hover:ring-accent-solid shadow-lg cursor-pointer"
                 @click="navigateToProject(project.link)"
                 @mouseleave="handleMouseLeave"
                 @mousemove="handleMouseMove">

          <div class="mb-12">
            <div class="flex items-center justify-between mb-2">
              <span class="text-sm text-ink-dim">{{ project.type }} {{ project.date }}</span>
              <span aria-hidden="true" class="text-2xl">{{ projectEmojis[project.title] }}</span>
            </div>
            <h3 class="text-xl font-bold text-ink mb-4">{{ project.title }}</h3>
            <div class="flex flex-wrap gap-2">
              <span v-for="tag in project.tags"
                    :key="tag"
                    class="px-3 py-1 text-xs font-medium rounded-full bg-warn-fill text-ink">
                {{ tag }}
              </span>
            </div>
          </div>

          <div class="flex items-center gap-3">
            <img :alt="project.title" :src="project.icon" class="w-6 h-6"/>
            <div>
              <div class="text-ink font-medium">{{ project.title }}</div>
              <div class="text-sm text-ink-dim">{{ project.description }}</div>
            </div>
          </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Mobile View - Swiper Cards -->
    <div class="md:hidden">
      <h2 v-reveal="{ y: 24 }" class="text-4xl font-bold text-center mb-12">
        <span aria-hidden="true" class="mr-2">💼</span>{{ t('common.myProjects') }}
      </h2>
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
          <div class="project-card bg-surface rounded-xl p-6 h-full">
            <div class="mb-12">
              <div class="flex items-center justify-between mb-2">
                <span class="text-sm text-ink-dim">{{ project.type }} {{ project.date }}</span>
                <span aria-hidden="true" class="text-2xl">{{ projectEmojis[project.title] }}</span>
              </div>
              <h3 class="text-xl font-bold text-ink mb-4">{{ project.title }}</h3>
              <div class="flex flex-wrap gap-2">
                <span v-for="tag in project.tags"
                      :key="tag"
                      class="px-3 py-1 text-xs font-medium rounded-full bg-warn-fill text-ink">
                  {{ tag }}
                </span>
              </div>
            </div>

            <div class="flex items-center gap-3">
              <img :alt="project.title" :src="project.icon" class="w-6 h-6"/>
              <div>
                <div class="text-ink font-medium">{{ project.title }}</div>
                <div class="text-sm text-ink-dim">{{ project.description }}</div>
              </div>
            </div>
          </div>
        </SwiperSlide>
      </Swiper>
    </div>

    <div v-reveal="{ y: 18 }" class="text-center mt-12">
      <a class="px-6 py-3 rounded-full bg-surface shadow-sm hover:shadow-md transition-shadow" href="/projects">
        {{ t('common.moreProjects') }}
      </a>
    </div>
  </section>
</template>

<style scoped>
.hp-stage {
  min-height: 100vh;
}

.hp-viewport {
  overflow: hidden;
}

.hp-track {
  display: flex;
  gap: 1.5rem;
  will-change: transform;
}

.hp-card {
  flex: 0 0 clamp(300px, 42vw, 460px);
}

.hp-hint {
  letter-spacing: 0.08em;
}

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
  /* the card effect stacks its slides past the container edge; unclipped, that
     widened the document on a phone */
  overflow: hidden;
}

.swiper-slide {
  background-position: center;
  background-size: cover;
  min-height: 400px;
}

:deep(.swiper-pagination-bullet) {
  background-color: theme('colors.purple.500');
}

:deep(.swiper-pagination-bullet-active) {
  background-color: theme('colors.purple.700');
}
</style>
