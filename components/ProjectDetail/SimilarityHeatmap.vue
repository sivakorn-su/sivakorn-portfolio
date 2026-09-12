<script lang="ts" setup>
import {computed, onBeforeUnmount, ref} from 'vue'
import {animate, utils} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'
import {dtw, referenceContour, warpedContour} from '~/composables/useDtw'

/**
 * The speaker-similarity matrix, computed live rather than screenshotted. Eight
 * speakers, each a different speaking rate and baseline pitch, every pair run
 * through the same DTW used elsewhere on this page.
 */

const speakers = [
  {id: 'F01', rate: 1.00, drift: 0.00},
  {id: 'F02', rate: 1.08, drift: 0.02},
  {id: 'F03', rate: 0.94, drift: 0.01},
  {id: 'F04', rate: 1.15, drift: 0.03},
  {id: 'M01', rate: 0.86, drift: -0.14},
  {id: 'M02', rate: 0.92, drift: -0.12},
  {id: 'M03', rate: 1.05, drift: -0.16},
  {id: 'M04', rate: 0.78, drift: -0.11}
]

const base = referenceContour(40)
const contours = speakers.map(s => warpedContour(base, s.rate, s.drift))

const matrix = speakers.map((_, i) =>
  speakers.map((__, j) => (i === j ? 0 : dtw(contours[i], contours[j]).distance))
)

const maxD = Math.max(...matrix.flat())

const cells = computed(() =>
  matrix.flatMap((row, i) => row.map((v, j) => ({i, j, v, key: `${i}-${j}`})))
)

/** blue (similar) → white → red (different), the convention the study's plots use */
const colorFor = (v: number) => {
  const t = maxD ? v / maxD : 0
  if (t < 0.5) {
    const k = t / 0.5
    return `rgb(${Math.round(59 + k * 196)}, ${Math.round(102 + k * 153)}, ${Math.round(184 + k * 71)})`
  }
  const k = (t - 0.5) / 0.5
  return `rgb(255, ${Math.round(255 - k * 165)}, ${Math.round(255 - k * 199)})`
}

const hovered = ref<{i: number; j: number; v: number} | null>(null)

const sameGroup = (i: number, j: number) => speakers[i].id[0] === speakers[j].id[0]

// the finding the plot is meant to show, stated as a number rather than a vibe
const summary = computed(() => {
  let within = 0, withinN = 0, across = 0, acrossN = 0
  for (let i = 0; i < speakers.length; i++) {
    for (let j = i + 1; j < speakers.length; j++) {
      if (sameGroup(i, j)) { within += matrix[i][j]; withinN++ }
      else { across += matrix[i][j]; acrossN++ }
    }
  }
  return {within: within / withinN, across: across / acrossN}
})

const root = ref<HTMLElement | null>(null)

const prime = () => {
  const els = root.value?.querySelectorAll('.hm-cell')
  if (!els?.length) return
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  utils.set(els, {opacity: 0, scale: 0.4})
}

const play = () => {
  const els = root.value?.querySelectorAll('.hm-cell')
  if (!els?.length) return
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    utils.set(els, {opacity: 1, scale: 1})
    return
  }
  utils.set(els, {opacity: 0, scale: 0.4})
  // diagonal sweep, so the matrix reads as being filled in rather than pasted
  animate(els, {
    opacity: 1,
    scale: 1,
    duration: 380,
    delay: (_: unknown, k: number) => (Math.floor(k / 8) + (k % 8)) * 42,
    ease: 'out(3)'
  })
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => {
  hovered.value = null
})
</script>

<template>
  <figure ref="root" class="hm">
    <h3 class="hm__title">Pairwise DTW distance, computed live</h3>

    <div class="hm__grid-wrap">
      <div class="hm__grid">
        <div class="hm__corner"></div>
        <div v-for="s in speakers" :key="`c-${s.id}`" class="hm__head">{{ s.id }}</div>

        <template v-for="(s, i) in speakers" :key="`r-${s.id}`">
          <div class="hm__head hm__head--row">{{ s.id }}</div>
          <div
              v-for="cell in cells.filter(c => c.i === i)"
              :key="cell.key"
              :class="['hm-cell', hovered && (hovered.i === cell.i || hovered.j === cell.j) && 'is-lit']"
              :style="{background: cell.i === cell.j ? '#eef2ff' : colorFor(cell.v)}"
              @mouseenter="hovered = cell"
              @mouseleave="hovered = null"
          >{{ cell.i === cell.j ? '—' : cell.v.toFixed(2) }}</div>
        </template>
      </div>
    </div>

    <p class="hm__readout">
      <template v-if="hovered && hovered.i !== hovered.j">
        <strong>{{ speakers[hovered.i].id }} ↔ {{ speakers[hovered.j].id }}</strong>
        — DTW distance {{ hovered.v.toFixed(3) }},
        {{ sameGroup(hovered.i, hovered.j) ? 'same group' : 'across groups' }}.
      </template>
      <template v-else>Hover a cell to read the pair.</template>
    </p>

    <figcaption class="hm__caption">
      Mean distance within a group is <strong>{{ summary.within.toFixed(3) }}</strong>, across groups
      <strong>{{ summary.across.toFixed(3) }}</strong> — the separation the study is looking for. Contours here are
      synthesised per speaker (rate and baseline pitch); the algorithm is the same one the project ran on JVS_ver1.
    </figcaption>
  </figure>
</template>

<style scoped>
.hm {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem;
}

.hm__title {
  font-size: 1rem;
  font-weight: 700;
  color: #111827;
  letter-spacing: 0;
  margin-bottom: 0.9rem;
}

.hm__grid-wrap {
  overflow-x: auto;
}

.hm__grid {
  display: grid;
  grid-template-columns: 3rem repeat(8, minmax(2.6rem, 1fr));
  gap: 3px;
  min-width: 420px;
}

.hm__corner {
  min-height: 1.5rem;
}

.hm__head {
  display: grid;
  place-items: center;
  font-size: 0.72rem;
  font-weight: 600;
  color: #6b7280;
}

.hm__head--row {
  justify-content: end;
  padding-right: 0.4rem;
}

.hm-cell {
  display: grid;
  place-items: center;
  aspect-ratio: 1;
  border-radius: 3px;
  font-size: 0.65rem;
  font-variant-numeric: tabular-nums;
  color: #1f2937;
  cursor: default;
  transition: outline-color 0.15s;
  outline: 2px solid transparent;
}

.hm-cell.is-lit {
  outline-color: #4f46e5;
}

.hm__readout {
  margin-top: 0.85rem;
  font-size: 0.85rem;
  color: #374151;
  min-height: 1.4rem;
}

.hm__caption {
  margin-top: 0.5rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: #4b5563;
}

.hm__caption strong, .hm__readout strong {
  color: #111827;
}
</style>
