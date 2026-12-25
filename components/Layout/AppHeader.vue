<template>
  <nav ref="navEl"
       :class="isScrolled || menuOpen ? 'shadow-sm border-b border-line-soft' : 'border-b border-transparent'"
       class="fixed top-0 left-0 right-0 bg-surface/90 backdrop-blur z-50 transition-shadow duration-300">
    <div class="max-w-4xl mx-auto px-4">
      <div class="flex items-center h-16">
        <!-- Logo -->
        <router-link class="mr-auto py-2 sm:px-4 rounded text-ink font-bold whitespace-nowrap text-sm min-[360px]:text-base"
                     to="/">
          <span class="hidden min-[375px]:inline">🧑‍💻&nbsp;</span>{{ t('nav.brand') }}
        </router-link>

        <!-- Below `sm` the links do not fit beside the name in either language,
             so they move into a panel under the bar. The button comes before them
             here so that Tab goes from it straight into the links it opened. -->
        <button
            ref="menuButton"
            :aria-expanded="menuOpen"
            :aria-label="t('nav.menu')"
            aria-controls="site-menu"
            class="menu-btn order-last ml-1.5 sm:hidden"
            type="button"
            @click="menuOpen = !menuOpen"
        >
          <svg aria-hidden="true" viewBox="0 0 24 24">
            <path v-if="menuOpen" d="M6 6l12 12M18 6 6 18"/>
            <path v-else d="M4 7h16M4 12h16M4 17h16"/>
          </svg>
        </button>

        <!-- Navigation Links -->
        <div
            id="site-menu"
            :class="menuOpen ? 'flex' : 'hidden'"
            class="absolute inset-x-0 top-full flex-col px-4 py-2 bg-surface border-b border-line-soft shadow-sm
                   sm:static sm:flex sm:flex-row sm:items-center sm:gap-6 sm:p-0 sm:mr-6
                   sm:bg-transparent sm:border-0 sm:shadow-none"
        >
          <router-link
              v-for="item in navItems"
              :key="item.path"
              :class="{ 'text-accent': item.path === currentPath }"
              :to="item.path"
              class="py-3 sm:py-0 whitespace-nowrap text-ink-muted hover:text-accent transition-colors"
              @click="menuOpen = false"
          >
            {{ t(item.key) }}
          </router-link>
        </div>

        <div class="flex items-center gap-1.5 sm:pl-2 sm:border-l border-line-soft">
          <LocaleToggle/>
          <ThemeToggle/>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import {computed, onBeforeUnmount, onMounted, ref, watch} from 'vue';
import {useRoute} from 'vue-router';
import LocaleToggle from '~/components/Layout/LocaleToggle.vue';
import ThemeToggle from '~/components/Layout/ThemeToggle.vue';

const route = useRoute();
const {t} = useI18n();

// lifts the bar off the page once you start scrolling
const isScrolled = ref(false);
const onScroll = () => {
  isScrolled.value = window.scrollY > 8;
};

const navEl = ref(null);
const menuButton = ref(null);
const menuOpen = ref(false);

const onPointerDown = (e) => {
  if (menuOpen.value && !navEl.value?.contains(e.target)) menuOpen.value = false;
};
const onKeydown = (e) => {
  if (e.key !== 'Escape' || !menuOpen.value) return;
  menuOpen.value = false;
  menuButton.value?.focus();
};

// covers the ways of leaving a page that are not a tap on one of these links
watch(() => route.path, () => { menuOpen.value = false; });

onMounted(() => {
  onScroll();
  window.addEventListener('scroll', onScroll, {passive: true});
  document.addEventListener('pointerdown', onPointerDown);
  document.addEventListener('keydown', onKeydown);
});

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll);
  document.removeEventListener('pointerdown', onPointerDown);
  document.removeEventListener('keydown', onKeydown);
});

const navItems = [
  {key: 'nav.home', path: '/'},
  {key: 'nav.about', path: '/about-my-self'},
  {key: 'nav.projects', path: '/projects'}
];

const currentPath = computed(() => route.path);
</script>

<style scoped>
/* same size and states as ThemeToggle, which it sits next to */
.menu-btn {
  width: 2.1rem;
  height: 2.1rem;
  border-radius: 0.55rem;
  color: var(--ink-dim);
  transition: color 0.2s, background-color 0.2s;
}

.menu-btn:hover,
.menu-btn[aria-expanded='true'] {
  color: var(--accent-text);
  background: var(--surface-well);
}

.menu-btn:focus-visible {
  outline: 2px solid var(--accent-link);
  outline-offset: 2px;
}

.menu-btn svg {
  width: 1.15rem;
  height: 1.15rem;
  margin: auto;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
}
</style>
