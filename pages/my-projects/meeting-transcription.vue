<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto py-12 lg:py-24 text-content">
    <section class="bg-raised rounded-lg border border-edge p-6 md:p-8 shadow-sm">
      <p class="text-sm font-semibold text-accent mb-3">{{ $t('detail.transcription.stack') }}</p>
      <h1 class="text-3xl md:text-4xl font-bold text-content mb-6">
        {{ $t('detail.transcription.title') }}
      </h1>
      <p class="text-content-muted leading-relaxed mb-8">
        {{ $t('detail.transcription.summary') }}
      </p>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-muted border border-edge p-5">
          <h2 class="text-xl font-semibold mb-4">{{ $t('detail.transcription.coreTitle') }}</h2>
          <ul class="space-y-3 text-content-muted">
            <li v-for="(item, index) in core" :key="index">{{ item }}</li>
          </ul>
        </article>

        <article class="rounded-lg bg-muted border border-edge p-5">
          <h2 class="text-xl font-semibold mb-4">{{ $t('detail.transcription.deliveryTitle') }}</h2>
          <ul class="space-y-3 text-content-muted">
            <li v-for="(item, index) in delivery" :key="index">{{ item }}</li>
          </ul>
        </article>
      </div>
    </section>
  </div>
</template>

<script lang="ts" setup>
const {t, tm, rt} = useI18n()

const core = computed(() =>
    (tm('detail.transcription.core') as unknown[]).map(entry => rt(entry as string))
)
const delivery = computed(() =>
    (tm('detail.transcription.delivery') as unknown[]).map(entry => rt(entry as string))
)

useSeoMeta({
  title: () => t('seo.transcription.title'),
  description: () => t('seo.transcription.description'),
  ogTitle: () => t('seo.transcription.title'),
  ogDescription: () => t('seo.transcription.description')
})
</script>
