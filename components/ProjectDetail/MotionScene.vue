<script lang="ts" setup>
import {computed, ref} from 'vue'
import {type SceneBuild, useMotionScene} from '~/composables/useMotionScene'

/**
 * The frame every project's motion graphic sits in: a stage, the beats it is cut
 * into, and one button. The scenes own what is on the stage and how it moves;
 * this owns the transport, so all six behave the same.
 *
 * Captions are in the page rather than drawn on the stage. Every beat's text is
 * always in the DOM, and the beats are buttons, so the explanation is reachable
 * without ever watching the animation.
 */

const props = defineProps<{
  title: string
  beats: { label: string; text: string }[]
  build: SceneBuild
  /** what on the stage is made up, and what is not */
  note?: string
}>()

const {tm} = useI18n()

const copy = tm({
  en: {play: 'Play', pause: 'Pause', replay: 'Replay'},
  th: {play: 'เล่น', pause: 'หยุด', replay: 'เล่นอีกครั้ง'}
})

const stage = ref<HTMLElement | null>(null)
const bars = ref<HTMLElement[]>([])

// written straight to the element: this runs every frame, and none of it is
// anything Vue needs to know about
const paint = (beat: number, progress: number) => {
  bars.value.forEach((el, i) => {
    el.style.transform = `scaleX(${i < beat ? 1 : i === beat ? progress : 0})`
  })
}

const {beat, playing, finished, reduced, toggle, seek} = useMotionScene(stage, props.build, paint)

const action = computed(() =>
    playing.value ? copy.value.pause : finished.value ? copy.value.replay : copy.value.play
)
</script>

<template>
  <figure class="ms">
    <div class="ms__bar">
      <p class="ms__title">{{ title }}</p>
      <button v-if="!reduced" class="ms__btn" type="button" @click="toggle">
        <svg aria-hidden="true" viewBox="0 0 12 12">
          <path v-if="playing" d="M3 2v8M9 2v8"/>
          <path v-else-if="finished" d="M10 6a4 4 0 1 1-1.3-3M9 .8V3.2H6.6"/>
          <path v-else class="is-solid" d="M3 1.8 10 6l-7 4.2z"/>
        </svg>
        {{ action }}
      </button>
    </div>

    <div ref="stage" class="ms__stage">
      <slot/>
    </div>

    <figcaption class="ms__caption">
      <ol class="ms__beats">
        <li v-for="(b, i) in beats" :key="b.label" :class="['ms__beat', i === beat && 'is-on']">
          <button :aria-current="i === beat ? 'step' : undefined" class="ms__pick" type="button" @click="seek(i)">
            <span aria-hidden="true" class="ms__track"><i ref="bars"></i></span>
            <span class="ms__label">{{ b.label }}</span>
          </button>
          <p class="ms__text"><strong aria-hidden="true">{{ b.label }}</strong>{{ b.text }}</p>
        </li>
      </ol>
      <p v-if="note" class="ms__note">{{ note }}</p>
    </figcaption>
  </figure>
</template>

<style scoped>
.ms {
  margin: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  overflow: hidden;
}

.ms__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.85rem 1.25rem;
}

.ms__title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
  color: var(--ink);
}

.ms__btn {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  flex: none;
  min-height: 2.25rem;
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  padding: 0.3rem 0.85rem;
  font-size: 0.8rem;
  color: var(--ink-muted);
}

.ms__btn:hover {
  background: var(--border-soft);
  color: var(--ink);
}

.ms__btn svg {
  width: 0.75rem;
  height: 0.75rem;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ms__btn .is-solid {
  fill: currentColor;
}

.ms__btn:focus-visible,
.ms__pick:focus-visible {
  outline: 2px solid var(--accent-link);
  outline-offset: 2px;
}

/* clipped, because things fly in from outside their final place */
.ms__stage {
  position: relative;
  overflow: hidden;
  padding: 1.75rem 1.5rem;
  background: var(--surface-sunken);
  border-block: 1px solid var(--border-soft);
}

.ms__caption {
  padding: 1.1rem 1.25rem 1.2rem;
}

.ms__beats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1.25rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.ms__pick {
  display: block;
  width: 100%;
  text-align: left;
}

.ms__track {
  display: block;
  height: 3px;
  margin-bottom: 0.65rem;
  border-radius: 999px;
  background: var(--surface-well);
  overflow: hidden;
}

.ms__track i {
  display: block;
  height: 100%;
  background: var(--accent-solid);
  transform-origin: left center;
}

.ms__label {
  font-size: 0.88rem;
  font-weight: 600;
  line-height: 1.4;
  color: var(--ink-dim);
  transition: color 0.25s;
}

.is-on .ms__label,
.ms__pick:hover .ms__label {
  color: var(--ink);
}

.ms__text {
  margin: 0.3rem 0 0;
  font-size: 0.82rem;
  line-height: 1.6;
  color: var(--ink-dim);
  transition: color 0.25s;
}

.is-on .ms__text {
  color: var(--ink-2);
}

/* the label again, for the phone layout, where the buttons are bare bars */
.ms__text strong {
  display: none;
  font-weight: 600;
  color: var(--ink);
}

.ms__note {
  margin: 1rem 0 0;
  font-size: 0.78rem;
  line-height: 1.55;
  color: var(--ink-dim);
}

/* on a phone only the current beat's text is shown, but all four share one grid
   cell, so the panel is as tall as the longest and never changes height while it
   plays: two sections further down one of these pages are pinned */
@media (max-width: 767px) {
  .ms__bar {
    padding-inline: 1rem;
  }

  .ms__stage {
    padding: 1.25rem 1rem;
  }

  .ms__caption {
    padding-inline: 1rem;
  }

  .ms__beats {
    gap: 0 0.5rem;
  }

  .ms__beat {
    display: contents;
  }

  .ms__pick {
    position: relative;
    grid-row: 1;
    padding-block: 0.6rem;
  }

  .ms__track {
    margin-bottom: 0;
  }

  .ms__label {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
  }

  .ms__text {
    grid-area: 2 / 1 / 3 / -1;
    margin: 0;
    font-size: 0.88rem;
    visibility: hidden;
  }

  .ms__text strong {
    display: block;
  }

  .is-on .ms__text {
    visibility: visible;
  }
}
</style>

<!-- the one primitive every scene shares: a wire with a packet on it. Driven by
     custom properties rather than transforms so that one tween is right in both
     orientations, across on a desktop and down on a phone. -->
<style>
.ms-pipe {
  --d: 1;
  --p: 0;
  --o: 0;
  position: relative;
  display: block;
  align-self: center;
  width: 100%;
  min-width: 1.5rem;
  height: 2px;
}

.ms-pipe::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 999px;
  background: var(--accent-dim);
  transform: scaleX(var(--d));
  transform-origin: left center;
}

.ms-pipe::after {
  content: '';
  position: absolute;
  top: 50%;
  left: calc(var(--p) * 100%);
  width: 0.65rem;
  height: 0.65rem;
  margin: -0.325rem 0 0 -0.325rem;
  border-radius: 999px;
  background: var(--accent-link);
  opacity: var(--o);
}

@media (max-width: 767px) {
  .ms-pipe--turn {
    justify-self: center;
    width: 2px;
    min-width: 0;
    height: 1.5rem;
  }

  .ms-pipe--turn::before {
    transform: scaleY(var(--d));
    transform-origin: center top;
  }

  .ms-pipe--turn::after {
    left: 50%;
    top: calc(var(--p) * 100%);
  }
}
</style>
