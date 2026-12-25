<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {createTimeline, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * The extraction benchmark as bars rather than a table: how many claims each
 * model found on the same 40 posts, and what share of them it attributed to
 * the creator. The bars grow on arrival so the gap between them is the story.
 */

const rows = [
  {model: 'Claude Haiku', claims: 67, attributed: 10, numbers: 4, validator: '57 errors', chosen: false},
  {model: 'Codex, first default', claims: 34, attributed: 34, numbers: 1, validator: 'passed', chosen: false},
  {model: 'Codex, gpt-6.1-sol', claims: 94, attributed: 94, numbers: 0, validator: 'passed', chosen: true}
]
const maxClaims = Math.max(...rows.map(r => r.claims))

const root = ref<HTMLElement | null>(null)
let tl: ReturnType<typeof createTimeline> | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const bars = () => [...(root.value?.querySelectorAll<HTMLElement>('.xb-fill') ?? [])]

const prime = () => {
  if (reduced()) return
  utils.set(bars(), {scaleX: 0})
}

const play = () => {
  tl?.revert()
  if (reduced()) {
    utils.set(bars(), {scaleX: 1})
    return
  }
  tl = createTimeline()
  tl.add(bars(), {
    scaleX: [0, 1],
    duration: 900,
    delay: (_: unknown, i: number) => i * 160,
    ease: 'out(3)'
  })
}

usePlayInView(root, play, prime)
onBeforeUnmount(() => tl?.revert())
</script>

<template>
  <figure ref="root" class="xb">
    <div class="xb__bar">
      <h3 class="xb__title">Three models on the same 40 posts</h3>
      <button class="xb__replay" type="button" @click="play">↻ Replay</button>
    </div>

    <div class="xb__legend">
      <span><i class="xb__swatch xb__swatch--found"/> claims found</span>
      <span><i class="xb__swatch xb__swatch--attr"/> of those, attributed to the creator</span>
    </div>

    <div v-for="r in rows" :key="r.model" :class="['xb-row', {'xb-row--chosen': r.chosen}]">
      <div class="xb-row__head">
        <span class="xb-row__model">{{ r.model }}</span>
        <span v-if="r.chosen" class="xb-row__badge">chosen</span>
      </div>
      <div class="xb-track">
        <div :style="{ width: (r.claims / maxClaims) * 100 + '%' }" class="xb-fill xb-fill--found">
          <span>{{ r.claims }}</span>
        </div>
      </div>
      <div class="xb-track">
        <div :style="{ width: (r.attributed / maxClaims) * 100 + '%' }" class="xb-fill xb-fill--attr">
          <span>{{ r.attributed }} / {{ r.claims }}</span>
        </div>
      </div>
      <p class="xb-row__meta">
        Numbers not in their quote: {{ r.numbers }} · Validator: {{ r.validator }}
      </p>
    </div>

    <figcaption class="xb__caption">
      The cheaper model found more items than the first default, but most were relayed news stated as fact. Both of
      those runs came before the spec required every claim to be attributed, so their dark bars show what they did
      without being asked, not a fair score against the last one. A follow-up round on the chosen model compared reasoning effort: medium missed real
      claims, and extra-high found about 20% more than high for about 40% more time. High was kept for the months
      already done, and extra-high was used for the rest.
    </figcaption>
  </figure>
</template>

<style scoped>
.xb {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.xb__bar {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.xb__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ink);
}

.xb__replay {
  flex: none;
  white-space: nowrap;
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.xb__replay:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.xb__legend {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
  margin-bottom: 1rem;
}

.xb__swatch {
  display: inline-block;
  width: 0.7rem;
  height: 0.7rem;
  border-radius: 2px;
  vertical-align: -1px;
  margin-right: 0.3rem;
}

.xb__swatch--found { background: #c4b5fd; }
.xb__swatch--attr { background: #7c3aed; }

.xb-row {
  padding: 0.75rem;
  border-radius: 0.5rem;
  margin-bottom: 0.5rem;
}

.xb-row--chosen {
  background: var(--accent-fill-soft);
}

.xb-row__head {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.4rem;
}

.xb-row__model {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--ink);
}

.xb-row__badge {
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--accent-text);
  background: var(--accent-fill);
  border-radius: 999px;
  padding: 0.1rem 0.5rem;
}

.xb-track {
  height: 1.3rem;
  background: var(--border-soft);
  border-radius: 4px;
  margin-bottom: 0.3rem;
  overflow: hidden;
}

.xb-fill {
  height: 100%;
  border-radius: 4px;
  transform-origin: left center;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 0.4rem;
  min-width: 3.2rem;
}

.xb-fill span {
  font-size: 0.72rem;
  font-weight: 700;
  white-space: nowrap;
}

.xb-fill--found { background: #c4b5fd; color: #3b0764; }
.xb-fill--attr { background: #7c3aed; color: #fff; }

.xb-row__meta {
  font-size: 0.75rem;
  color: var(--ink-dim);
  margin-top: 0.2rem;
}

.xb__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
}
</style>
