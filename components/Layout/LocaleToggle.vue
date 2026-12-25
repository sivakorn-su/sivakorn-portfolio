<script lang="ts" setup>
import {LOCALE_LABEL, type Locale} from '~/i18n/messages'

const {locale, locales, setLocale, t} = useI18n()

const pick = (next: Locale) => {
  if (next !== locale.value) setLocale(next)
}
</script>

<template>
  <div :aria-label="t('locale.switch')" class="lt" role="group">
    <button
        v-for="code in locales"
        :key="code"
        :aria-pressed="code === locale"
        :class="['lt__opt', code === locale && 'is-on']"
        type="button"
        @click="pick(code)"
    >
      {{ LOCALE_LABEL[code] }}
    </button>
  </div>
</template>

<style scoped>
.lt {
  display: inline-flex;
  align-items: center;
  gap: 0.1rem;
  padding: 0.15rem;
  border-radius: 0.55rem;
  background: var(--surface-well);
}

.lt__opt {
  padding: 0.2rem 0.5rem;
  border-radius: 0.4rem;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--ink-dim);
  transition: color 0.2s, background-color 0.2s;
}

.lt__opt:hover {
  color: var(--ink);
}

.lt__opt.is-on {
  background: var(--surface);
  color: var(--accent-text);
  box-shadow: var(--shadow-sm);
}

.lt__opt:focus-visible {
  outline: 2px solid var(--accent-link);
  outline-offset: 1px;
}
</style>
