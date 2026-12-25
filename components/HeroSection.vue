<script setup>
import {computed,onBeforeUnmount, onMounted, ref} from 'vue';
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import {ScrambleTextPlugin} from 'gsap/ScrambleTextPlugin';
import FlairMark from '~/components/FlairMark.vue';

const {tm} = useI18n()

/** framework and language names inside the bio stay verbatim */
const copy = tm({
  en: {
    roles: ['Full-Stack Developer', 'Vue & Nuxt Developer', '.NET & FastAPI Developer', 'AI Product Engineer'],
    greeting: "Hi, I'm Note",
    bioBefore: "I'm a ",
    bioRole: 'Full-Stack Developer',
    bioMiddle: ' with over 2 years of professional experience delivering production-grade web applications across backend and frontend systems. My work spans .NET, FastAPI, Next.js, Svelte, Laravel, and Vue.js, with recent focus on ',
    bioAi: 'AI-powered products',
    bioAfter: ' including chatbot platforms, image generation tools, API gateways, and meeting transcription services.',
    stats: ['Years building', 'Companies', 'Projects shipped'],
    country: '🇹🇭 Thailand',
    available: 'Available for new projects'
  },
  th: {
    roles: ['Full-Stack Developer', 'Vue & Nuxt Developer', '.NET & FastAPI Developer', 'AI Product Engineer'],
    greeting: 'สวัสดี ผมโน้ตครับ',
    bioBefore: 'ผมเป็น ',
    bioRole: 'Full-Stack Developer',
    bioMiddle: ' ที่มีประสบการณ์ทำงานกว่า 2 ปี ส่งมอบเว็บแอปพลิเคชันระดับใช้งานจริงทั้งฝั่งหลังบ้านและหน้าบ้าน งานของผมครอบคลุม .NET, FastAPI, Next.js, Svelte, Laravel และ Vue.js โดยช่วงหลังโฟกัสที่ ',
    bioAi: 'ผลิตภัณฑ์ที่ขับเคลื่อนด้วย AI',
    bioAfter: ' ทั้งแพลตฟอร์มแชทบอท เครื่องมือสร้างภาพ API gateway และระบบถอดเสียงประชุม',
    stats: ['ปีที่ทำงาน', 'บริษัท', 'โปรเจกต์ที่ส่งมอบ'],
    country: '🇹🇭 ประเทศไทย',
    available: 'รับงานใหม่อยู่'
  }
})

const roles = computed(() => copy.value.roles)

const STAT_VALUES = [
  {value: 2, suffix: '+'},
  {value: 4, suffix: ''},
  {value: 6, suffix: ''}
]

const stats = computed(() => STAT_VALUES.map((x, i) => ({...x, label: copy.value.stats[i]})))

const root = ref(null);
let ctx = null;

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger, ScrambleTextPlugin);

  ctx = gsap.context((self) => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // sticker slabs wipe out from behind the words they highlight
    const slabs = self.selector('.sticker');
    if (slabs.length && !reduced) {
      gsap.from(slabs, {
        scaleX: 0,
        duration: 0.7,
        stagger: 0.14,
        delay: 0.5,
        ease: 'power3.inOut',
        transformOrigin: 'left center'
      });
    }

    // counters roll up once, when the row first arrives
    self.selector('.stat-value').forEach((el) => {
      const target = Number(el.dataset.value);
      if (reduced) {
        el.textContent = String(target);
        return;
      }
      const counter = {v: 0};
      gsap.to(counter, {
        v: target,
        duration: 1.4,
        ease: 'power2.out',
        onUpdate: () => {
          el.textContent = String(Math.round(counter.v));
        },
        scrollTrigger: {trigger: el, start: 'top 92%', once: true}
      });
    });

    // the role line cycles through what he actually builds, decoding each time
    const roleEl = self.selector('.role-scramble')[0];
    if (roleEl && !reduced) {
      const tl = gsap.timeline({repeat: -1, paused: true});
      roles.value.forEach((role, i) => {
        tl.to(roleEl, {
          duration: 0.9,
          scrambleText: {text: role, chars: 'lowerCase', speed: 0.5}
        }, i * 2.8);
      });

      // no point burning frames on a line nobody is looking at
      ScrollTrigger.create({
        trigger: roleEl,
        start: 'top bottom',
        end: 'bottom top',
        onToggle: (s) => (s.isActive ? tl.play() : tl.pause())
      });
    }
  }, root.value);
});

onBeforeUnmount(() => ctx?.revert());
</script>

<template>
  <section ref="root" class="profile-container mt-24 px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto py-12 lg:py-24">
    <!-- kept outside the reveal below: that directive animates its own children's
         autoAlpha, and the mark sets its own opacity when its loop starts -->
    <FlairMark class="hero-mark" size="clamp(3.25rem, 6.5vw, 5rem)"/>

    <div class="hero-body flex flex-col md:flex-row justify-between items-start gap-8">
      <!-- Left content -->
      <div v-reveal:stagger="{ each: 0.12, y: 34 }" class="flex-1">
        <h1 class="text-4xl font-bold mb-2 flex items-center gap-2">
          {{ copy.greeting }}<span class="wave-emoji">👋</span>
        </h1>

        <p class="role-line text-xl text-ink-dim mb-6 font-medium">
          <span class="role-scramble">{{ roles[0] }}</span>
        </p>

        <p class="text-ink-2 mb-6 leading-relaxed">
          {{ copy.bioBefore }}<span class="sticker sticker--amber">{{ copy.bioRole }}</span>{{ copy.bioMiddle }}<span
            class="sticker sticker--violet">{{ copy.bioAi }}</span>{{ copy.bioAfter }}
        </p>

        <dl class="stats flex flex-wrap gap-x-10 gap-y-4 mb-6">
          <div v-for="stat in stats" :key="stat.label">
            <dt class="text-3xl font-bold text-ink tabular-nums">
              <span :data-value="stat.value" class="stat-value">0</span>{{ stat.suffix }}
            </dt>
            <dd class="text-sm text-ink-dim">{{ stat.label }}</dd>
          </div>
        </dl>

        <div class="flex items-center gap-2 mb-4">
          <span class="text-ink-muted">{{ copy.country }}</span>
        </div>

        <div class="flex items-center gap-2 mb-6">
          <span class="inline-block w-2 h-2 bg-ok-solid rounded-full"></span>
          <span class="text-ink-muted">{{ copy.available }}</span>
        </div>

        <!-- Social Links -->
        <div class="flex gap-4">
          <a class="text-ink-muted hover:text-ink" href="https://www.linkedin.com/in/sivakorn-suttisom/"
             target="_blank">
            <svg class="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
              <path
                  d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22 0H2C.9 0 0 .9 0 2v20c0 1.1.9 2 2 2h20c1.1 0 2-.9 2-2V2c0-1.1-.9-2-2-2z"
              />
            </svg>
          </a>
          <a class="text-ink-muted hover:text-ink" href="https://github.com/sivakorn-su" target="_blank">
            <svg class="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
              <path
                  d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/>
            </svg>
          </a>
        </div>
      </div>

      <!-- Right content - Profile Image -->
      <div v-reveal="{ scale: 0.9, y: 16, delay: 0.15, duration: 1.1 }" class="w-full md:w-80">
        <!-- drifts against the column beside it as the page scrolls -->
        <div class="relative" data-speed="0.85">
          <img
              alt="Profile"
              class="w-full h-auto rounded-full"
              src="/icons/image_cropped.png"
          />
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.profile-container {
  position: relative;
}

.hero-mark {
  position: absolute;
  top: 0.25rem;
  left: clamp(1rem, 4vw, 2.5rem);
  z-index: 0;
  pointer-events: none;
}

.hero-body {
  position: relative;
  z-index: 1;
}

.wave-emoji {
  animation: wave 2.5s infinite;
  transform-origin: 70% 70%;
  display: inline-block;
}

@keyframes wave {
  0% { transform: rotate(0deg); }
  10% { transform: rotate(14deg); }
  20% { transform: rotate(-8deg); }
  30% { transform: rotate(14deg); }
  40% { transform: rotate(-4deg); }
  50% { transform: rotate(10deg); }
  60% { transform: rotate(0deg); }
  100% { transform: rotate(0deg); }
}

/* the role line swaps text constantly, so hold its box steady */
.role-line {
  min-height: 1.75rem;
}

/* highlighted phrases sit on a slab that wipes out from behind them */
.sticker {
  position: relative;
  z-index: 0; /* own stacking context, so the slab stays behind the words only */
  display: inline-block;
  padding: 0 0.28em;
  font-weight: 600;
  color: var(--ink);
  white-space: nowrap;
}

.sticker::before {
  content: '';
  position: absolute;
  inset: 0.05em -0.05em 0.02em;
  z-index: -1;
  border-radius: 0.2em;
  transform: rotate(-1.2deg);
}

.sticker--amber::before {
  background: var(--warn-line);
}

.sticker--violet::before {
  background: var(--accent-line);
  transform: rotate(1deg);
}

.stats {
  border-top: 1px solid var(--border-soft);
  border-bottom: 1px solid var(--border-soft);
  padding: 1rem 0;
}
</style>
