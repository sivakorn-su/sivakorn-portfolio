<script lang="ts" setup>
import {computed} from 'vue'

/**
 * Three states, not two: light, dark, and following the operating system.
 * A two-way switch quietly throws the third away — someone who has never touched
 * it is on `system`, and a toggle would strand them on whichever side it landed.
 *
 * `colorMode.preference` is what the reader chose; `colorMode.value` is what that
 * resolves to right now. The icon shows the resolved theme, the label names the
 * preference.
 */
const colorMode = useColorMode()

const ORDER = ['system', 'light', 'dark'] as const
type Mode = typeof ORDER[number]

const preference = computed<Mode>(() => (ORDER.includes(colorMode.preference as Mode)
    ? colorMode.preference as Mode
    : 'system'))

const {t} = useI18n()
const label = computed(() => t(`theme.${preference.value}`))

const isDark = computed(() => colorMode.value === 'dark')

const cycle = () => {
  const next = ORDER[(ORDER.indexOf(preference.value) + 1) % ORDER.length]
  // colour is the only thing that should change; a page of scroll-driven panels
  // mid-transition looks like a fault
  const root = document.documentElement
  root.classList.add('theme-switching')
  colorMode.preference = next
  window.setTimeout(() => root.classList.remove('theme-switching'), 120)
}
</script>

<template>
  <button
      :aria-label="label"
      :title="label"
      class="tt"
      type="button"
      @click="cycle"
  >
    <ClientOnly>
      <span aria-hidden="true" class="tt__ico">
        <svg v-if="preference === 'system'" viewBox="0 0 24 24">
          <path d="M3.5 5.5h17v11h-17z"/>
          <path d="M9 20.5h6"/>
          <path d="M12 16.5v4"/>
        </svg>
        <svg v-else-if="isDark" viewBox="0 0 24 24">
          <path d="M20 13.5A8.5 8.5 0 0 1 10.5 4a8.5 8.5 0 1 0 9.5 9.5z"/>
        </svg>
        <svg v-else viewBox="0 0 24 24">
          <circle cx="12" cy="12" r="4.2"/>
          <path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2"/>
          <path d="m5.3 5.3 1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6"/>
        </svg>
      </span>
      <template #fallback>
        <span aria-hidden="true" class="tt__ico tt__ico--placeholder"></span>
      </template>
    </ClientOnly>
  </button>
</template>

<style scoped>
.tt {
  display: grid;
  place-items: center;
  width: 2.1rem;
  height: 2.1rem;
  border-radius: 0.55rem;
  color: var(--ink-dim);
  transition: color 0.2s, background-color 0.2s;
}

.tt:hover {
  color: var(--accent-text);
  background: var(--surface-well);
}

.tt:focus-visible {
  outline: 2px solid var(--accent-link);
  outline-offset: 2px;
}

.tt__ico svg {
  width: 1.15rem;
  height: 1.15rem;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* holds the space before hydration, so the bar does not jump */
.tt__ico--placeholder {
  display: block;
  width: 1.15rem;
  height: 1.15rem;
}
</style>
