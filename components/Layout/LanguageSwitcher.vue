<script lang="ts" setup>
import {computed} from 'vue'

const {locale, locales} = useI18n()
const switchLocalePath = useSwitchLocalePath()

const available = computed(() => (locales.value as Array<{ code: string; name?: string }>))

// Two locales only, so the control offers the one you are not currently on.
const other = computed(() => available.value.find(l => l.code !== locale.value) ?? available.value[0])
</script>

<template>
  <NuxtLink
      :aria-label="`${$t('a11y.switchLanguage')}: ${other.name}`"
      :title="other.name"
      :to="switchLocalePath(other.code)"
      class="flex h-9 items-center justify-center rounded-full border border-edge px-3 text-sm font-medium text-content-muted transition-colors hover:border-accent hover:text-accent focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
  >
    {{ other.code.toUpperCase() }}
  </NuxtLink>
</template>
