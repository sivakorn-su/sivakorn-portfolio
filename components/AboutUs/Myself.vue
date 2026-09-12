<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import gsap from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'

/**
 * The bio as one large statement that reads itself, in the shape gsap.com uses
 * for its own intro: oversized type held on screen while the words light up one
 * at a time, with a handful of chosen words landing in an accent colour rather
 * than every word being treated the same.
 *
 * The words are spans in the markup rather than a SplitText pass, because which
 * ones are accented is a content decision, not something to infer — and it
 * sidesteps waiting on fonts before the split can measure.
 */

type Word = { t: string; a?: boolean }

const LINE: Word[] = [
  {t: 'I'}, {t: 'build'}, {t: 'production-grade'}, {t: 'web'}, {t: 'applications'},
  {t: 'end'}, {t: 'to'}, {t: 'end'}, {t: '—'},
  {t: '.NET', a: true}, {t: 'and'}, {t: 'FastAPI', a: true}, {t: 'on'}, {t: 'the'}, {t: 'back,'},
  {t: 'Next.js', a: true}, {t: 'Svelte', a: true}, {t: 'and'}, {t: 'Nuxt', a: true},
  {t: 'on'}, {t: 'the'}, {t: 'front.'},
  {t: 'Lately'}, {t: 'that'}, {t: 'has'}, {t: 'meant'},
  {t: 'AI', a: true}, {t: 'chatbot', a: true}, {t: 'platforms', a: true}, {t: 'with'},
  {t: 'retrieval'}, {t: 'behind'}, {t: 'them,'},
  {t: 'an'}, {t: 'API'}, {t: 'gateway,'}, {t: 'and'},
  {t: 'speech'}, {t: 'transcription.'}
]

const DIM = '#c8ccd4'
const LIT = '#111827'
const ACCENT = '#7c3aed'

const root = ref<HTMLElement | null>(null)
let mm: gsap.MatchMedia | null = null
let timer: ReturnType<typeof setTimeout> | null = null

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger)

  // ScrollSmoother does not exist during a child's own onMounted, and pinType is
  // chosen when the trigger is built rather than re-derived on refresh
  timer = setTimeout(() => {
    const el = root.value
    if (!el) return

    mm = gsap.matchMedia()

    mm.add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
      const words = gsap.utils.toArray<HTMLElement>('.ms__word', el)
      gsap.set(words, {color: DIM})

      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: el,
          start: 'center center',
          end: '+=90%',
          pin: true,
          pinType: 'transform',
          scrub: 0.5,
          invalidateOnRefresh: true
        }
      })

      // one tween per word, placed by its position in the sentence, so the
      // paragraph lights left to right at the speed the reader scrolls
      words.forEach((word, i) => {
        tl.to(word, {
          color: word.dataset.accent === 'true' ? ACCENT : LIT,
          duration: 0.4,
          ease: 'none'
        }, (i / words.length) * 10)
      })

      setTimeout(() => ScrollTrigger.refresh(), 0)

      return () => gsap.set(words, {clearProps: 'color'})
    })
  }, 0)
})

onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
  mm?.revert()
  mm = null
})
</script>

<template>
  <div class="ms">
    <div class="ms__intro">
      <h1 v-reveal:words="{ each: 0.06 }" class="ms__name">My name is Sivakorn Suttisom</h1>
      <h2 v-reveal="{ y: 22, delay: 0.1 }" class="ms__alias">but you can call me Note &nbsp;🎵</h2>
      <p v-reveal="{ y: 20, delay: 0.15 }" class="ms__where">
        🖥️ &nbsp;Full-Stack Developer &nbsp;·&nbsp; 🇹🇭 &nbsp;Thailand &nbsp;·&nbsp; 🎓 &nbsp;B.Sc. Information
        Technology, Kasetsart University Sriracha, GPA 3.52
      </p>
    </div>

    <div ref="root" class="ms__statement">
      <p class="ms__line">
        <span
            v-for="(word, i) in LINE"
            :key="i"
            :data-accent="word.a ? 'true' : 'false'"
            class="ms__word"
        >{{ word.t }}</span>
      </p>
    </div>
  </div>
</template>

<style scoped>
.ms {
  color: #111827;
}

.ms__intro {
  max-width: 56rem;
  margin: 0 auto;
  padding: 4rem 1.25rem 0;
  text-align: center;
}

.ms__name {
  font-size: clamp(2rem, 4.6vw, 3rem);
  font-weight: 500;
  line-height: 1.15;
  margin: 0 0 1rem;
}

.ms__alias {
  font-size: clamp(1.35rem, 2.6vw, 1.9rem);
  font-weight: 500;
  margin: 0 0 1.5rem;
}

.ms__where {
  margin: 0;
  font-size: 0.95rem;
  line-height: 1.8;
  color: #6b7280;
}

/* the statement: held on screen while it reads itself */
.ms__statement {
  max-width: 62rem;
  margin: 0 auto;
  padding: 5rem 1.25rem 6rem;
}

.ms__line {
  margin: 0;
  font-size: clamp(1.5rem, 3.4vw, 2.6rem);
  font-weight: 500;
  line-height: 1.35;
  letter-spacing: -0.01em;
  text-wrap: balance;
}

.ms__word {
  display: inline-block;
  margin-right: 0.28em;
}

/* off the scrub — a phone, or reduced motion — the sentence is simply read,
   with the same words picked out */
.ms__word[data-accent='true'] {
  color: #7c3aed;
}

@media (min-width: 768px) and (prefers-reduced-motion: no-preference) {
  .ms__word[data-accent='true'] {
    color: inherit;
  }
}
</style>
