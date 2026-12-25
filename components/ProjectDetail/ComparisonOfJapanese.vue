<script lang="ts" setup>
import 'swiper/css';
import 'swiper/css/navigation';
import 'swiper/css/pagination';
import {Autoplay, EffectCards, Pagination} from 'swiper/modules';

import JapaneseScene from '~/components/ProjectDetail/JapaneseScene.vue';
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue';
import DtwAlignment from '~/components/ProjectDetail/DtwAlignment.vue';
import WorkflowDiagram from '~/components/ProjectDetail/WorkflowDiagram.vue';
import SpeechPipeline from '~/components/ProjectDetail/SpeechPipeline.vue';
import SimilarityHeatmap from '~/components/ProjectDetail/SimilarityHeatmap.vue';
import IntensityPitch from '~/components/ProjectDetail/IntensityPitch.vue';
import DtwCostSurface from '~/components/ProjectDetail/DtwCostSurface.vue';

const swiperModules = [Pagination, EffectCards, Autoplay];

const userDashboardImages = [
  {
    src: '/my-project/user-dashbord.png',
    alt: 'user-dashboard'
  },
  {
    src: '/my-project/user-booking.png',
    alt: 'user-booking'
  },
  {
    src: '/my-project/calendar.png',
    alt: 'calendar'
  }
];

const screens = import.meta.glob<string>('~/assets/ui/comparison-of-japanese/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>

<template>
  <ReadingProgress/>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto my-auto py-4 sm:py-6 lg:py-24">
    <img v-reveal:wipe="{ duration: 1.1 }" alt="Japanese DTW Project Header" class="on-paper w-full mb-10 rounded-lg shadow-lg" src="/my-project/dtw.png">

    <!-- Main Features Section -->
    <section class="py-12">
      <h1 v-reveal="{ y: 26 }" class="text-3xl font-bold text-accent mb-8 flex items-center">
        <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🎌</span>
        <span>Comparison of Japanese Sounds Using Dynamic Time Warping</span>
      </h1>

      <JapaneseScene class="mb-8"/>
      <SystemScreens class="mb-8" :files="screens" slug="comparison-of-japanese"/>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
        <!-- Left Column: Project Purpose -->
        <div v-reveal="{ y: 40 }" class="bg-surface p-6 rounded-lg shadow-md hover:shadow-lg transition-shadow">
          <h2 class="text-2xl font-semibold mb-6 flex items-center">
            <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🎯</span>
            <span>Project Purpose</span>
          </h2>
          <ul class="space-y-4">
            <li class="flex items-start hover:bg-surface-sunken p-2 rounded-md transition-all">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">⚡</div>
              <p class="flex-1">
                This app compares sound patterns and measures their similarity,
                designed for students who want to practice Japanese pronunciation
                against native speaker references.
              </p>
            </li>
          </ul>
        </div>

        <!-- Right Column: Technologies -->
        <div v-reveal="{ y: 40 }" class="bg-surface p-6 rounded-lg shadow-md hover:shadow-lg transition-shadow">
          <h2 class="text-2xl font-semibold mb-6 flex items-center">
            <span aria-hidden="true" class="heading-emoji flex items-center justify-center">⚙️</span>
            <span>Tech Stack</span>
          </h2>
          <ul class="space-y-4">
            <li class="feature-item">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">🐍</div>
              <p class="flex-1">Python - Core analysis engine</p>
            </li>
            <li class="feature-item">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">🎙️</div>
              <p class="flex-1">Dataset: JVS_ver1 - Japanese voice samples</p>
            </li>
            <li class="feature-item">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">🔊</div>
              <p class="flex-1">Vosk-model-ja-0.22 - Speech recognition toolkit</p>
            </li>
            <li class="feature-item">
              <div aria-hidden="true" class="emoji-wrapper flex items-center justify-center">📊</div>
              <p class="flex-1">Praat - Audio analysis program</p>
            </li>
          </ul>
        </div>
      </div>

      <!-- Workflow Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">⏱️</span>
          <span>Workflow</span>
        </h2>
        <ClientOnly>
          <WorkflowDiagram/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original diagram</summary>
          <img alt="Project Workflow Diagram" class="on-paper w-full rounded-lg shadow-md mt-3" src="/my-project/workflow.png">
        </details>
      </section>

      <!-- Speech Analysis Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🔍</span>
          <span>Speech Analysis</span>
        </h2>
        <ClientOnly>
          <SpeechPipeline/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original Praat capture</summary>
          <img alt="Speech Data Transformation" class="on-paper w-full rounded-lg shadow-md mt-3"
               src="/my-project/transform-data.png">
        </details>
      </section>

      <!-- Dataset Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">💾</span>
          <span>Dataset: JVS_ver1</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="JVS Dataset Overview" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/dataset.png">
      </section>

      <!-- Voice Recognition Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🗣️</span>
          <span>Speech Recognition</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="Vosk Model Speech Recognition" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/DataPrediction.png">
        <p class="text-ink-2">
          Using vosk-model-ja-0.22, a specialized toolkit for Japanese speech recognition and analysis.
        </p>
      </section>

      <!-- Data Transformation Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">📈</span>
          <span>Intensity & Pitch Conversion</span>
        </h2>
        <ClientOnly>
          <IntensityPitch/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original figures 2–4</summary>
          <img alt="Audio to Intensity and Pitch Transformation" class="on-paper w-full rounded-lg shadow-md mt-3"
               src="/my-project/ConvertToIntensityAndPitch.png">
        </details>
      </section>

      <!-- Speaker Comparison Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🔊</span>
          <span>Speaker Comparison</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="Male and Female Speaker Comparison" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/compear.png">
        <p class="text-ink-2">
          Visual representation of speech patterns between male and female speakers.
        </p>
      </section>

      <!-- DTW Explanation Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🔄</span>
          <span>Dynamic Time Warping</span>
        </h2>
        <p class="text-ink-2 leading-relaxed mb-6">
          Dynamic Time Warping measures similarity between time-dependent sequences. It finds the optimal alignment
          between two series by stretching or compressing segments to absorb differences in speed, which is what makes
          it usable for comparing speech regardless of how fast someone talks.
        </p>

        <!-- runs the real algorithm in the browser, client-only for three.js/WebGL -->
        <ClientOnly>
          <DtwAlignment/>
          <template #fallback>
            <div class="dtw-placeholder">Loading the interactive alignment…</div>
          </template>
        </ClientOnly>

        <ClientOnly>
          <DtwCostSurface class="mt-6"/>
        </ClientOnly>

        <p class="text-sm text-ink-dim mt-4">
          Both visualisations run the same DTW implementation used in the project, over synthetic pitch contours so the
          page stays interactive. The study itself ran it against Praat pitch tracks extracted from JVS_ver1.
        </p>
      </section>

      <!-- Heatmap Comparison Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🌡️</span>
          <span>Speaker Similarity Heatmap</span>
        </h2>
        <ClientOnly>
          <SimilarityHeatmap/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original heatmaps from the study</summary>
          <img alt="Speaker Comparison Heatmap" class="on-paper w-full rounded-lg shadow-md mt-3" src="/my-project/heatmap.png">
        </details>
      </section>

      <!-- Results Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-3xl font-bold text-accent mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🏁</span>
          <span>Comparison Results</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="Final Comparison Results" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/Result.png">
        <p class="text-ink-2 leading-relaxed">
          The final analysis shows quantifiable similarities and differences between speakers,
          providing valuable feedback for pronunciation practice.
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
  background-color: var(--border-soft);
  transform: translateX(5px);
}

h1, h2, h3 {
  letter-spacing: 0.05em;
}

.original-figure {
  margin-top: 1rem;
  font-size: 0.85rem;
}

.original-figure summary {
  cursor: pointer;
  color: var(--ink-dim);
  width: fit-content;
}

.original-figure summary:hover {
  color: var(--chart-6);
}

.dtw-placeholder {
  display: grid;
  place-items: center;
  min-height: 320px;
  border-radius: 0.75rem;
  border: 1px solid var(--border);
  background: var(--surface-sunken);
  color: var(--ink-dim);
  font-size: 0.9rem;
}

section {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

section:hover {
  transform: translateY(-2px);
}
</style>
