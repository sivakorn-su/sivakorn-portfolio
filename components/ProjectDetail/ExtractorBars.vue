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
      <h3 class="xb__title">Same 40 posts, same spec, same validator</h3>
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
      The cheaper model found more items, but most were relayed news stated as fact. A follow-up round on the
      chosen model compared reasoning effort: medium missed real claims, extra-high cost more tokens, and high
      was kept.
    </figcaption>
  </figure>
</template>

<style scoped>
.xb {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem 1.25rem 1rem;
}

.xb__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.xb__title {
  font-size: 1rem;
  font-weight: 700;
  color: #111827;
}

.xb__replay {
  border: 1px solid #d1d5db;
  border-radius: 999px;
  padding: 0.3rem 0.8rem;
  font-size: 0.78rem;
  color: #4b5563;
}

.xb__replay:hover {
  background: #f3f4f6;
  color: #111827;
}

.xb__legend {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  font-size: 0.78rem;
  color: #4b5563;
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
  background: #faf5ff;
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
  color: #111827;
}

.xb-row__badge {
  font-size: 0.7rem;
  font-weight: 700;
  color: #6d28d9;
  background: #ede9fe;
  border-radius: 999px;
  padding: 0.1rem 0.5rem;
}

.xb-track {
  height: 1.3rem;
  background: #f3f4f6;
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
  color: #6b7280;
  margin-top: 0.2rem;
}

.xb__caption {
  margin-top: 0.75rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: #4b5563;
}
</style>
