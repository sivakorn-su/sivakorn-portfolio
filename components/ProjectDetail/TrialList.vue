<script lang="ts" setup>
import type {Bar, Trial} from '~/types/projectStory'

/**
 * What was tried, what came of it, and what was decided.
 *
 * A measured trial shows its figures as bars with the basis printed under them.
 * A choice that was never measured says so on its label and uses different
 * words, so the two cannot be mistaken for each other.
 */

defineProps<{ trials: Trial[] }>()

const {tm} = useI18n()

const copy = tm({
  en: {
    choice: 'A choice, not a measurement',
    tried: 'What I tried', result: 'What happened', so: 'So',
    obvious: 'The obvious way', trouble: 'Why it falls short', instead: 'What I did instead',
    basis: 'Measured on',
    verdict: {used: 'Used', dropped: 'Not used', open: 'Still open'}
  },
  th: {
    choice: 'เป็นการเลือก ไม่มีตัวเลขวัด',
    tried: 'ลองอะไร', result: 'เกิดอะไรขึ้น', so: 'เลยตัดสินใจว่า',
    obvious: 'วิธีที่คนมักนึกถึง', trouble: 'ทำไมยังไม่พอ', instead: 'ผมเลยทำแบบนี้',
    basis: 'วัดจาก',
    verdict: {used: 'ใช้จริง', dropped: 'ไม่ใช้', open: 'ยังไม่จบ'}
  }
})

const width = (rows: Bar[], value: number) => `${(value / Math.max(...rows.map(r => r.value))) * 100}%`
</script>

<template>
  <ol class="trial">
    <li v-for="t in trials" :key="t.title" v-reveal="{ y: 26 }" class="trial__item">
      <div class="trial__head">
        <h3>{{ t.title }}</h3>
        <span v-if="t.kind === 'measured'" :class="['trial__chip', `is-${t.verdict}`]">{{ t.chip ?? copy.verdict[t.verdict] }}</span>
        <span v-else class="trial__chip">{{ copy.choice }}</span>
      </div>

      <dl v-if="t.kind === 'measured'" class="trial__cols">
        <div><dt>{{ copy.tried }}</dt><dd>{{ t.tried }}</dd></div>
        <div><dt>{{ copy.result }}</dt><dd>{{ t.result }}</dd></div>
        <div class="is-end"><dt>{{ copy.so }}</dt><dd>{{ t.so }}</dd></div>
      </dl>
      <dl v-else class="trial__cols">
        <div><dt>{{ copy.obvious }}</dt><dd>{{ t.obvious }}</dd></div>
        <div><dt>{{ copy.trouble }}</dt><dd>{{ t.trouble }}</dd></div>
        <div class="is-end"><dt>{{ copy.instead }}</dt><dd>{{ t.instead }}</dd></div>
      </dl>

      <template v-if="t.kind === 'measured'">
        <figure v-if="t.bars" class="trial__fig">
          <figcaption>{{ t.bars.unit }}</figcaption>
          <ul>
            <li v-for="b in t.bars.rows" :key="b.name" :class="{ 'is-best': b.best }">
              <span class="trial__name">{{ b.name }}</span>
              <span aria-hidden="true" class="trial__track"><i :style="{ width: width(t.bars.rows, b.value) }"/></span>
              <strong>{{ b.shown }}</strong>
            </li>
          </ul>
        </figure>
        <p class="trial__basis"><span>{{ t.basisLabel ?? copy.basis }}</span> {{ t.basis }}</p>
      </template>
    </li>
  </ol>
</template>

<style scoped>
.trial {
  display: grid;
  gap: 1.25rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.trial__item {
  padding: 1.25rem;
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  background: var(--surface);
}

.trial__head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.6rem 1rem;
  margin-bottom: 1rem;
}

.trial__head h3 {
  margin: 0;
  font-size: 1.15rem;
  line-height: 1.45;
  font-weight: 600;
  letter-spacing: 0;
}

.trial__chip {
  padding: 0.2rem 0.7rem;
  border-radius: 999px;
  background: var(--surface-well);
  color: var(--ink-muted);
  font-size: 0.8rem;
  font-weight: 600;
}

.trial__chip.is-used {
  background: var(--accent-fill);
  color: var(--accent-text-strong);
}

.trial__chip.is-open {
  background: var(--warn-fill);
  color: var(--warn-text-strong);
}

.trial__cols {
  display: grid;
  gap: 1rem;
  margin: 0;
}

.trial__cols dt {
  margin-bottom: 0.25rem;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ink-dim);
}

.trial__cols dd {
  margin: 0;
  line-height: 1.7;
  color: var(--ink-2);
}

.trial__cols .is-end dt {
  color: var(--accent-text);
}

.trial__cols .is-end dd {
  color: var(--ink);
  font-weight: 500;
}

.trial__fig {
  margin: 1.35rem 0 0;
}

.trial__fig figcaption {
  margin-bottom: 0.6rem;
  font-size: 0.85rem;
  color: var(--ink-muted);
}

.trial__fig ul {
  display: grid;
  gap: 0.55rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.trial__fig li {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 0.2rem 0.75rem;
  font-size: 0.9rem;
}

.trial__name {
  color: var(--ink-2);
}

.trial__fig strong {
  font-variant-numeric: tabular-nums;
  color: var(--ink-2);
}

.trial__track {
  grid-column: 1 / -1;
  grid-row: 2;
  height: 0.6rem;
  border-radius: 999px;
  background: var(--surface-well);
  overflow: hidden;
}

.trial__track i {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: var(--ink-faint);
}

.trial__fig .is-best .trial__track i {
  background: var(--accent-solid);
}

.trial__fig .is-best strong,
.trial__fig .is-best .trial__name {
  color: var(--accent-text);
  font-weight: 600;
}

.trial__basis {
  margin: 1rem 0 0;
  font-size: 0.85rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.trial__basis span {
  font-weight: 600;
}

@media (min-width: 768px) {
  .trial__item {
    padding: 1.5rem 1.6rem;
  }

  .trial__cols {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1.75rem;
  }

  .trial__fig li {
    grid-template-columns: minmax(9rem, 15rem) minmax(0, 1fr) 5.5rem;
  }

  .trial__track {
    grid-column: auto;
    grid-row: auto;
  }

  .trial__fig strong {
    text-align: right;
  }
}
</style>
