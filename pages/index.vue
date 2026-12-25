<template>
  <div>
    <Teleport to="body">
      <div
          v-if="isLoading"
          :class="{ 'loading-overlay--out': isIntroLeaving }"
          class="loading-overlay"
      >
        <intro></intro>
      </div>
    </Teleport>

    <div
        :class="{ 'opacity-hidden': isLoading, 'opacity-visible': !isLoading }"
        class="content"
    >
      <SectionProgress/>

      <div :data-flow-section="t('home.whoIAm')">
        <HeroSection></HeroSection>
      </div>
      <div :data-flow-section="t('home.whereWorked')">
        <ProjectSlider></ProjectSlider>
      </div>
      <div :data-flow-section="t('home.buildWith')">
        <MainStack></MainStack>
      </div>
      <div :data-flow-section="t('home.certificates')">
        <certificate></certificate>
      </div>
      <div :data-flow-section="t('home.projects')">
        <ProjectSection></ProjectSection>
      </div>
    </div>
  </div>
</template>

<script setup>
import Certificate from "~/components/AboutUs/Certificate.vue";
import SectionProgress from "~/components/SectionProgress.vue";
import GithubContribution from "~/components/GithubContribution.vue";

const {t} = useI18n();

const isLoading = ref(false);
const isIntroLeaving = ref(false);

const INTRO_HOLD = 3000;
const INTRO_FADE = 600;

// Flagged during setup, not onMounted: children mount before their parent, so
// the section reveals would otherwise miss it and play behind the splash.
if (import.meta.client && localStorage.getItem('hasVisited') !== 'true') {
  document.documentElement.dataset.intro = 'running';
}

onMounted(() => {
  if (typeof window !== 'undefined') {
    isLoading.value = localStorage.getItem('hasVisited') !== 'true';

    if (!localStorage.getItem('hasVisited')) {
      // fade the splash out rather than cutting straight to the page
      setTimeout(() => {
        isIntroLeaving.value = true;
      }, INTRO_HOLD);

      setTimeout(() => {
        isLoading.value = false;
        localStorage.setItem('hasVisited', 'true');
        delete document.documentElement.dataset.intro;
        window.dispatchEvent(new Event('intro:done'));
      }, INTRO_HOLD + INTRO_FADE);
    }
  }
});

onBeforeUnmount(() => {
  // leaving mid-splash must not strand the reveals waiting on an event
  if (document.documentElement.dataset.intro === 'running') {
    delete document.documentElement.dataset.intro;
    window.dispatchEvent(new Event('intro:done'));
  }
});
</script>

<style scoped>
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1000;
  opacity: 1;
  transition: opacity 0.6s ease-in-out;
}

.loading-overlay--out {
  opacity: 0;
  pointer-events: none;
}

.content {
  transition: opacity 0.5s ease-in-out;
}

.opacity-hidden {
  opacity: 0;
  pointer-events: none;
}

.opacity-visible {
  opacity: 1;
  pointer-events: auto;
}
</style>