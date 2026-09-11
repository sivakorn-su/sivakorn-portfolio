<script lang="ts" setup>
import 'swiper/css';
import 'swiper/css/navigation';
import 'swiper/css/pagination';

const {t, tm, rt} = useI18n()

const techEmojis = ['🐍', '🎙️', '🔊', '📊']

const tech = computed(() =>
    (tm('detail.japanese.tech') as unknown[]).map(entry => rt(entry as string))
)

// Image-led sections share one shape, so they are driven from a list.
const sections = [
  {emoji: '⏱️', titleKey: 'detail.japanese.workflow', image: '/my-project/workflow.png'},
  {emoji: '🔍', titleKey: 'detail.japanese.speechAnalysis', image: '/my-project/transform-data.png'},
  {emoji: '💾', titleKey: 'detail.japanese.dataset', image: '/my-project/dataset.png'},
  {
    emoji: '🗣️',
    titleKey: 'detail.japanese.speechRecognition',
    image: '/my-project/DataPrediction.png',
    bodyKey: 'detail.japanese.speechRecognitionDesc'
  },
  {emoji: '📈', titleKey: 'detail.japanese.intensityPitch', image: '/my-project/ConvertToIntensityAndPitch.png'},
  {
    emoji: '🔊',
    titleKey: 'detail.japanese.speakerComparison',
    image: '/my-project/compear.png',
    bodyKey: 'detail.japanese.speakerComparisonDesc'
  },
  {emoji: '🔄', titleKey: 'detail.japanese.dtw', image: '/my-project/dtw.png', bodyKey: 'detail.japanese.dtwDesc'},
  {emoji: '🌡️', titleKey: 'detail.japanese.heatmap', image: '/my-project/heatmap.png'},
  {emoji: '🏁', titleKey: 'detail.japanese.results', image: '/my-project/Result.png', bodyKey: 'detail.japanese.resultsDesc'}
]
</script>

<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto my-auto py-4 sm:py-6 lg:py-24">
    <img :alt="t('detail.japanese.title')" class="w-full mb-10 rounded-lg shadow-lg" src="/my-project/dtw.png">

    <!-- Main Features Section -->
    <section class="py-12">
      <h1 class="text-3xl font-bold text-accent mb-8 flex items-center">
        <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🎌</span>
        <span>{{ $t('detail.japanese.title') }}</span>
      </h1>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
        <!-- Left Column: Project Purpose -->
        <div class="bg-raised border border-edge p-6 rounded-lg shadow-md hover:shadow-lg transition-shadow">
          <h2 class="text-2xl font-semibold mb-6 flex items-center text-content">
            <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🎯</span>
            <span>{{ $t('detail.japanese.purposeTitle') }}</span>
          </h2>
          <ul class="space-y-4">
            <li class="flex items-start hover:bg-muted p-2 rounded-md transition-all">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">⚡</div>
              <p class="flex-1 text-content-muted">{{ $t('detail.japanese.purpose') }}</p>
            </li>
          </ul>
        </div>

        <!-- Right Column: Technologies -->
        <div class="bg-raised border border-edge p-6 rounded-lg shadow-md hover:shadow-lg transition-shadow">
          <h2 class="text-2xl font-semibold mb-6 flex items-center text-content">
            <span aria-hidden="true" class="heading-emoji flex items-center justify-center">⚙️</span>
            <span>{{ $t('detail.techStack') }}</span>
          </h2>
          <ul class="space-y-4">
            <li v-for="(item, index) in tech" :key="index" class="feature-item">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">{{ techEmojis[index] }}</div>
              <p class="flex-1 text-content-muted">{{ item }}</p>
            </li>
          </ul>
        </div>
      </div>

      <section
          v-for="section in sections"
          :key="section.titleKey"
          class="bg-raised border border-edge p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow"
      >
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">{{ section.emoji }}</span>
          <span>{{ $t(section.titleKey) }}</span>
        </h2>
        <img :alt="t(section.titleKey)" :src="section.image" class="w-full rounded-lg shadow-md mb-6">
        <p v-if="section.bodyKey" class="text-content-muted leading-relaxed">
          {{ $t(section.bodyKey) }}
        </p>
      </section>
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
  display: inline-flex;
  margin-right: 0.75rem;
  font-size: 1.25em;
  width: 1.5em;
  height: 1.5em;
}

.feature-item {
  display: flex;
  align-items: center;
  padding: 0.5rem;
  border-radius: 0.375rem;
  transition: all 0.3s ease;
}

.feature-item:hover {
  background-color: rgb(var(--c-muted));
  transform: translateX(5px);
}

h1, h2, h3 {
  letter-spacing: 0.05em;
}

section {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

section:hover {
  transform: translateY(-2px);
}

@media (prefers-reduced-motion: reduce) {
  .feature-item:hover,
  section:hover {
    transform: none;
  }
}
</style>
