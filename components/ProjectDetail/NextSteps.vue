<script lang="ts" setup>
import type {NextStep} from '~/types/projectStory'

/** The last thing on every project page: what comes next, and the gap it closes. */

defineProps<{ steps: NextStep[]; lead: string }>()

const {tm} = useI18n()

const copy = tm({
  en: {nav: 'What is next', title: 'What is next?', why: 'Because'},
  th: {nav: 'จะทำอะไรต่อ', title: 'แล้วจะทำอะไรต่อ?', why: 'เพราะ'}
})
</script>

<template>
  <section id="next" :data-flow-section="copy.nav" class="nx" tabindex="-1">
    <h2 v-reveal:words="{ each: 0.07 }">{{ copy.title }}</h2>
    <p v-reveal="{ y: 20 }" class="nx__lead">{{ lead }}</p>

    <ol v-reveal:stagger="{ each: 0.1, y: 22 }">
      <li v-for="(s, i) in steps" :key="s.title">
        <b aria-hidden="true">{{ i + 1 }}</b>
        <div>
          <h3>{{ s.title }}</h3>
          <p><span>{{ copy.why }}</span> {{ s.why }}</p>
        </div>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.nx {
  margin-top: 4.5rem;
  scroll-margin-top: 6rem;
  color: var(--ink);
}

.nx:focus {
  outline: none;
}

.nx h2 {
  margin: 0 0 0.6rem;
  font-size: 1.5rem;
  line-height: 1.35;
  font-weight: 600;
  letter-spacing: 0;
}

.nx__lead {
  margin: 0 0 1.5rem;
  max-width: 46rem;
  line-height: 1.75;
  color: var(--ink-muted);
}

.nx ol {
  margin: 0;
  padding: 0;
  list-style: none;
  border-top: 1px solid var(--border);
}

.nx li {
  display: grid;
  grid-template-columns: 2.25rem minmax(0, 1fr);
  gap: 1rem;
  padding: 1.25rem 0;
  border-bottom: 1px solid var(--border);
}

.nx b {
  display: grid;
  place-items: center;
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 999px;
  background: var(--accent-fill);
  color: var(--accent-text-strong);
  font-size: 0.95rem;
}

.nx h3 {
  margin: 0.2rem 0 0.35rem;
  font-size: 1.1rem;
  line-height: 1.5;
  font-weight: 600;
  letter-spacing: 0;
}

.nx li p {
  margin: 0;
  max-width: 46rem;
  line-height: 1.7;
  color: var(--ink-2);
}

.nx li p span {
  font-weight: 600;
  color: var(--accent-text);
}

@media (min-width: 768px) {
  .nx h2 {
    font-size: 1.875rem;
  }
}
</style>
