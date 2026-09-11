<script lang="ts" setup>
import {computed} from 'vue'

const colorMode = useColorMode()
const {t} = useI18n()

const modes = ['system', 'light', 'dark'] as const
type Mode = typeof modes[number]

const icons: Record<Mode, string> = {
  system: 'i-heroicons-computer-desktop',
  light: 'i-heroicons-sun',
  dark: 'i-heroicons-moon'
}

const current = computed<Mode>(() => {
  const preference = colorMode.preference as Mode
  return modes.includes(preference) ? preference : 'system'
})

const label = computed(() => t(`theme.${current.value}`))

function cycle() {
  const next = modes[(modes.indexOf(current.value) + 1) % modes.length]
  colorMode.preference = next
}
</script>

<template>
  <!--
    The resolved theme is only knowable on the client, so render a neutral
    placeholder on the server to keep hydration clean.
  -->
  <ClientOnly>
    <button
        :aria-label="`${$t('a11y.switchTheme')}: ${label}`"
        :title="label"
        class="flex h-9 w-9 items-center justify-center rounded-full border border-edge text-content-muted transition-colors hover:border-accent hover:text-accent focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
        type="button"
        @click="cycle"
    >
      <UIcon :name="icons[current]" class="h-5 w-5"/>
    </button>

    <template #fallback>
      <div aria-hidden="true" class="h-9 w-9 rounded-full border border-edge"></div>
    </template>
  </ClientOnly>
</template>
