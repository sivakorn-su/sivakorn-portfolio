<template>
  <section class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto py-10 text-content">
    <h2 class="text-4xl font-medium leading-tight mb-10 text-center">
      <span aria-hidden="true">💼</span> &nbsp; {{ $t('experience.heading') }}
    </h2>

    <div class="space-y-6">
      <article
          v-for="experience in experiences"
          :key="experience.company"
          class="bg-raised border border-edge rounded-lg p-6 shadow-sm"
      >
        <div class="flex flex-col md:flex-row md:items-start md:justify-between gap-2 mb-4">
          <div>
            <h3 class="text-2xl font-semibold">{{ $t(`experience.${experience.key}.role`) }}</h3>
            <p class="text-content-muted">
              {{ experience.company }} · {{ $t(`experience.${experience.key}.location`) }}
            </p>
          </div>
          <p class="text-sm font-medium text-content-subtle">{{ $t(`experience.${experience.key}.period`) }}</p>
        </div>

        <ul class="space-y-3 text-content-muted leading-relaxed">
          <li
              v-for="(highlight, index) in highlightsOf(experience.key)"
              :key="index"
              class="flex gap-3"
          >
            <span aria-hidden="true" class="mt-2 h-2 w-2 shrink-0 rounded-full bg-accent"></span>
            <span>{{ highlight }}</span>
          </li>
        </ul>
      </article>
    </div>
  </section>
</template>

<script lang="ts" setup>
const {tm, rt} = useI18n()

// Company names stay untranslated; everything else is looked up by key.
const experiences = [
  {key: 'zenith', company: 'Zenith Comp'},
  {key: 'wawa', company: 'Wawa Service and Marketing Group Co., Ltd.'},
  {key: 'tamkang', company: 'Tamkang University'},
  {key: 'blcp', company: 'BLCP Power Co., Ltd.'}
]

// tm() returns the raw array of compiled messages; rt() renders each entry.
const highlightsOf = (key: string) =>
    (tm(`experience.${key}.highlights`) as unknown[]).map(entry => rt(entry as string))
</script>
