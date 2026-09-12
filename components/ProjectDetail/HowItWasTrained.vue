<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'
import TrainingRound from '~/components/ProjectDetail/TrainingRound.vue'

/**
 * How the adapter was actually made, for someone who has never trained a model.
 *
 * The shape of this is deliberately not a straight line. An outsider's mental
 * model is "train it, the accuracy goes up, you ship it". What actually happened
 * is that the first attempt halved the character error rate and was still not
 * shipped, because one page in a hundred came back as broken JSON. That
 * rejection is the whole point of the section, so the panel branches where the
 * gate failed rather than marching through numbered steps.
 *
 * Every number is read off the published artifacts. Two things matter and are
 * labelled on every row, because they are easy to conflate:
 *
 *   Round 1 compares the adapter against the base model with no adapter at all,
 *   on 100 test samples at 768px. (phase1_artifacts/metrics.json)
 *
 *   Round 2 compares one training branch against another, on all 559 test
 *   samples at 1024px. (the model card's own table)
 *
 * So the two "before" numbers are not the same thing, and neither are the two
 * "after" numbers.
 */

type Ingredient = { icon: string; name: string; detail: string }

const INGREDIENTS: Ingredient[] = [
  {
    icon: 'chip',
    name: 'Something that already reads',
    detail: 'Typhoon OCR 7B. It reads printed Thai well. Starting from nothing was never on the table.'
  },
  {
    icon: 'images',
    name: 'Pages, and what they say',
    detail: '2,234 to learn from and 559 held back. Each one is a photo of handwriting plus the true text.'
  },
  {
    icon: 'gpu',
    name: 'Two borrowed GPUs',
    detail: 'A pair of Tesla T4s on Kaggle, the model split across both because it does not fit on one.'
  },
  {
    icon: 'ruler',
    name: 'A way to tell if it worked',
    detail: 'Agreed before training, not after: how many characters are wrong, and does the answer still parse.'
  }
]

type Check = { label: string; pass: boolean; why: string }

/** mirrors the prop shape in TrainingRound.vue, which cannot export its own */
type Round = {
  tag: string
  branch: string
  title: string
  idea: string
  setup: { k: string; v: string }[]
  compared: string
  scope: string
  metrics: { label: string; before: number; after: number; dp: number; better: 'higher' | 'lower' }[]
  checks: Check[]
  verdict: string
  verdictNote: string
  shipped: boolean
}

const ROUNDS: Round[] = [
  {
    tag: 'Round one',
    branch: 'phase 1 · the sanity run',
    title: 'Does a small adapter move the needle at all?',
    idea: 'Before spending anything, find out whether this approach is even worth pursuing. Train briefly, on small images, and look.',
    setup: [
      {k: 'images at', v: '768px'},
      {k: 'training steps', v: '100'},
      {k: 'saved every', v: '25 steps'},
      {k: 'adapter rank', v: '16'}
    ],
    compared: 'Against the base model with no adapter at all',
    scope: '100 held-back samples',
    metrics: [
      {label: 'Characters wrong', before: 0.2846, after: 0.1531, dp: 4, better: 'lower'},
      {label: 'Thai characters right', before: 0.7154, after: 0.8469, dp: 4, better: 'higher'},
      {label: 'Whole page exactly right', before: 0.41, after: 0.43, dp: 2, better: 'higher'},
      {label: 'Answer still parses', before: 1.0, after: 0.99, dp: 2, better: 'higher'}
    ],
    checks: [
      {label: 'Fewer characters wrong', pass: true, why: 'the error rate almost halved'},
      {label: 'Not worse in some other way', pass: true, why: 'nothing else moved backwards'},
      {label: 'Loads again after upload', pass: true, why: 'downloaded back and re-run to prove it'},
      {label: 'Answers still parse', pass: false, why: 'one page in a hundred came back broken'}
    ],
    verdict: 'Not shipped',
    verdictNote: 'Kept as proof the idea works. Nothing goes live on three out of four.',
    shipped: false
  },
  {
    tag: 'Round two',
    branch: 'phase 2 · the one that shipped',
    title: 'Bigger pictures, a fairer mix, and longer at it',
    idea: 'Three changes at once, each with a reason: read the page at a higher resolution, stop letting one over-represented kind of sample dominate the mix, and train three times as long.',
    setup: [
      {k: 'images at', v: '1024px'},
      {k: 'training steps', v: '300'},
      {k: 'one slice cut to', v: '25%'},
      {k: 'adapter rank', v: '16'}
    ],
    compared: 'Against the previous branch, not against nothing',
    scope: 'All 559 held-back samples',
    metrics: [
      {label: 'Characters wrong', before: 0.156, after: 0.1336, dp: 4, better: 'lower'},
      {label: 'Thai characters right', before: 0.844, after: 0.8664, dp: 4, better: 'higher'},
      {label: 'Whole page exactly right', before: 0.4204, after: 0.4526, dp: 4, better: 'higher'},
      {label: 'Answer still parses', before: 1.0, after: 1.0, dp: 4, better: 'higher'}
    ],
    checks: [
      {label: 'Fewer characters wrong', pass: true, why: 'down again, on the full test set this time'},
      {label: 'Not worse in some other way', pass: true, why: 'every measure moved the right way'},
      {label: 'Loads again after upload', pass: true, why: 'same proof as before'},
      {label: 'Answers still parse', pass: true, why: 'every single one, this time'}
    ],
    verdict: 'Promoted, and published',
    verdictNote: 'Four out of four. This branch became the adapter anyone can download.',
    shipped: true
  }
]

type Prim =
    | { t: 'path'; d: string }
    | { t: 'circle'; cx: number; cy: number; r: number }
    | { t: 'line'; x1: number; y1: number; x2: number; y2: number }

const ICONS: Record<string, Prim[]> = {
  chip: [
    {t: 'path', d: 'M6.5 6.5h11v11h-11z'},
    {t: 'path', d: 'M10 10h4v4h-4z'},
    {t: 'line', x1: 9.5, y1: 6.5, x2: 9.5, y2: 3.5},
    {t: 'line', x1: 14.5, y1: 6.5, x2: 14.5, y2: 3.5},
    {t: 'line', x1: 9.5, y1: 17.5, x2: 9.5, y2: 20.5},
    {t: 'line', x1: 14.5, y1: 17.5, x2: 14.5, y2: 20.5},
    {t: 'line', x1: 6.5, y1: 9.5, x2: 3.5, y2: 9.5},
    {t: 'line', x1: 6.5, y1: 14.5, x2: 3.5, y2: 14.5},
    {t: 'line', x1: 17.5, y1: 9.5, x2: 20.5, y2: 9.5},
    {t: 'line', x1: 17.5, y1: 14.5, x2: 20.5, y2: 14.5}
  ],
  images: [
    {t: 'path', d: 'M7 7.5h13.5v11H7z'},
    {t: 'path', d: 'M4 5h13.5'},
    {t: 'path', d: 'M4 5v11.5'},
    {t: 'circle', cx: 11, cy: 11.5, r: 1.3},
    {t: 'path', d: 'M7 16.5 11 13l3 2.4 2.5-1.8 4 3.4'}
  ],
  gpu: [
    {t: 'path', d: 'M3 7.5h15v9H3z'},
    {t: 'path', d: 'M18 10h3v4h-3'},
    {t: 'circle', cx: 8, cy: 12, r: 2.2},
    {t: 'circle', cx: 14, cy: 12, r: 2.2}
  ],
  ruler: [
    {t: 'path', d: 'M3.5 14.5 14.5 3.5l6 6-11 11z'},
    {t: 'line', x1: 7.5, y1: 10.5, x2: 9.5, y2: 12.5},
    {t: 'line', x1: 10.5, y1: 7.5, x2: 12.5, y2: 9.5},
    {t: 'line', x1: 13.5, y1: 4.5, x2: 15.5, y2: 6.5}
  ]
}

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
const q = () => (root.value ? gsap.utils.selector(root.value) : null)

const prime = () => {
  const sel = q()
  if (!sel || reduced()) return
  gsap.set(sel('.ht-ing'), {autoAlpha: 0, y: 14})
}

const play = () => {
  const sel = q()
  if (!sel) return
  tl?.kill()

  if (reduced()) {
    gsap.set(sel('.ht-ing'), {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()
  tl.to(sel('.ht-ing'), {autoAlpha: 1, y: 0, duration: 0.4, stagger: 0.1, ease: 'power2.out'})
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <div ref="root" class="ht">
    <p class="ht__lead">First, four things you need</p>
    <div class="ht__ings">
      <article v-for="ing in INGREDIENTS" :key="ing.name" class="ht-ing">
        <span aria-hidden="true" class="ht__ico">
          <svg viewBox="0 0 24 24">
            <template v-for="(p, pi) in (ICONS[ing.icon] ?? [])" :key="pi">
              <path v-if="p.t === 'path'" :d="p.d"/>
              <circle v-else-if="p.t === 'circle'" :cx="p.cx" :cy="p.cy" :r="p.r"/>
              <line v-else :x1="p.x1" :x2="p.x2" :y1="p.y1" :y2="p.y2"/>
            </template>
          </svg>
        </span>
        <h4>{{ ing.name }}</h4>
        <p>{{ ing.detail }}</p>
      </article>
    </div>

    <p class="ht__lead ht__lead--gap">Then you try, and you check, and mostly you try again</p>

    <template v-for="r in ROUNDS" :key="r.tag">
      <TrainingRound :round="r" class="ht__round"/>

      <div v-if="!r.shipped" v-reveal="{ y: 18 }" class="ht__bridge">
        <span aria-hidden="true" class="ht__bico">
          <svg viewBox="0 0 24 24">
            <path d="M12 4v15"/>
            <path d="m6.5 13.5 5.5 5.5 5.5-5.5"/>
          </svg>
        </span>
        <p>
          <strong>So: a guess about why.</strong>
          The pictures were too small to read the fine marks above and below the line, one kind of sample was
          crowding out the rest, and a hundred steps is not very long. Change all three and measure again.
        </p>
      </div>
    </template>

    <div v-reveal="{ y: 20 }" class="ht__live">
      <span aria-hidden="true" class="ht__lico">
        <svg viewBox="0 0 24 24">
          <path d="M12 3.5 20 8v8l-8 4.5L4 16V8z"/>
          <path d="M12 12.2 20 8"/>
          <path d="M12 12.2V20.5"/>
          <path d="M12 12.2 4 8"/>
        </svg>
      </span>
      <div>
        <h4>And then it goes live</h4>
        <p>
          The winning branch is promoted to the default one, so anyone downloading the adapter gets that
          version. Only the trained part is published, about 190 MB, because the base model is someone else's
          and is already on the Hub. The known weakness goes in the description at the same time: the practice
          set and the test set share some of the same sentences, so the score is a comparison between attempts
          rather than a promise about handwriting nobody has seen. Later experiments live on their own branches
          and are deliberately left out of the headline.
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ht {
  margin: 0;
}

.ht__lead {
  margin: 0 0 0.8rem;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #9ca3af;
  font-weight: 600;
}

.ht__lead--gap {
  margin-top: 2rem;
}

.ht__ings {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
}

.ht-ing {
  border: 1px solid #f1f1f6;
  border-radius: 0.7rem;
  background: #fff;
  padding: 0.9rem;
}

.ht__ico svg {
  width: 1.7rem;
  height: 1.7rem;
  fill: none;
  stroke: #8b5cf6;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ht-ing h4 {
  margin: 0.6rem 0 0.3rem;
  font-size: 0.88rem;
  font-weight: 600;
  color: #111827;
  line-height: 1.35;
}

.ht-ing p {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.6;
  color: #6b7280;
}

.ht__round + .ht__round {
  margin-top: 1rem;
}

.ht__bridge {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  margin: 1rem 0;
  padding: 0.9rem 1rem;
  border-radius: 0.6rem;
  background: #f7f7fa;
}

.ht__bico svg,
.ht__lico svg {
  width: 1.5rem;
  height: 1.5rem;
  fill: none;
  stroke: #a78bfa;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ht__bridge p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.65;
  color: #4b5563;
}

.ht__bridge strong {
  color: #111827;
}

.ht__live {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
  margin-top: 1.4rem;
  padding: 1.1rem;
  border-radius: 0.75rem;
  border: 1px solid #ddd6fe;
  background: #fcfbff;
}

.ht__live h4 {
  margin: 0 0 0.35rem;
  font-size: 1rem;
  font-weight: 600;
  color: #111827;
}

.ht__live p {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.7;
  color: #4b5563;
}

@media (max-width: 900px) {
  .ht__ings {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .ht__ings {
    grid-template-columns: 1fr;
  }
}
</style>
