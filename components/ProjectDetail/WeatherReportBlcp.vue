<script lang="ts" setup>
const {tm, rt} = useI18n()

const objectiveEmojis = ['🌍', '🏥', '📱']
const techEmojis = ['🎨', '💅', '⚡', '🔷', '💾']

const objectives = computed(() =>
    (tm('detail.weather.objectives') as unknown[]).map(entry => rt(entry as string))
)
const tech = computed(() =>
    (tm('detail.weather.tech') as unknown[]).map(entry => rt(entry as string))
)
</script>

<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto justify-center items-center">
    <img alt="BLCP" class="w-full mb-10" src="/my-project/BLCP.png">

    <div class="py-12">
      <h1 class="text-3xl font-bold text-accent mb-8">
        <span aria-hidden="true" class="heading-emoji">🌦️</span> {{ $t('detail.weather.title') }}
      </h1>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
        <!-- Left Column: Why develop application -->
        <div class="bg-raised border border-edge p-6 rounded-lg shadow-md">
          <h2 class="text-2xl font-semibold mb-6 text-content">
            <span aria-hidden="true" class="heading-emoji">🎯</span> {{ $t('detail.weather.objectivesTitle') }}
          </h2>
          <ul class="space-y-4">
            <li v-for="(objective, index) in objectives" :key="index"
                class="flex items-start hover:bg-muted p-2 rounded-md">
              <div aria-hidden="true" class="emoji-wrapper">{{ objectiveEmojis[index] }}</div>
              <p class="flex-1 text-content-muted">{{ objective }}</p>
            </li>
          </ul>
        </div>

        <!-- Right Column: Tech Stack -->
        <div class="bg-raised border border-edge p-6 rounded-lg shadow-md">
          <h2 class="text-2xl font-semibold mb-6 text-content">
            <span aria-hidden="true" class="heading-emoji">⚙️</span> {{ $t('detail.techStack') }}
          </h2>
          <ul class="space-y-4">
            <li v-for="(item, index) in tech" :key="index"
                class="flex items-center hover:bg-muted p-2 rounded-md">
              <div aria-hidden="true" class="emoji-wrapper">{{ techEmojis[index] }}</div>
              <p class="flex-1 text-content-muted">{{ item }}</p>
            </li>
          </ul>
        </div>
      </div>
    </div>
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

h1, h2 {
  letter-spacing: 0.05em;
}
</style>
