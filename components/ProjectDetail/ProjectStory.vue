<script lang="ts" setup>
import {computed} from 'vue'
import TrialList from '~/components/ProjectDetail/TrialList.vue'
import {useJumpTo} from '~/composables/useJumpTo'
import type {ProjectStory} from '~/types/projectStory'

/**
 * The first half of every project page, for a reader who has never written code:
 * what it is, what was done and what that gave, what was tried and whether it
 * worked. It ends at a marked line, with the words the second half depends on,
 * so nobody walks into the technical part without being told.
 *
 * Headings are the questions a reader arrives with. The default slot holds the
 * project's animation and screenshots, which belong beside the plain answer.
 */

const props = defineProps<{ story: ProjectStory }>()

const {tm} = useI18n()
const jump = useJumpTo()

const copy = tm({
  en: {
    guide: 'On this page',
    nav: ['What it is', 'What I did', 'What I tried', 'How it works', 'What is next'],
    what: 'What is this, in plain words?',
    picture: 'Picture it like this',
    problem: 'The problem', does: 'What it does', now: 'Where it stands',
    done: 'What did I do, and what came of it?',
    did: 'What I did', got: 'What came of it',
    tried: 'What did I try, and did it work?',
    remember: 'In short',
    deeper: 'How does it work inside?',
    line: 'From here on it gets technical',
    words: 'Words you will meet below',
    with: 'Built with',
    skip: 'Skip to what is next'
  },
  th: {
    guide: 'หน้านี้เล่าอะไรบ้าง',
    nav: ['มันคืออะไร', 'ทำอะไรไปแล้ว', 'ลองอะไรมาบ้าง', 'ข้างในทำงานยังไง', 'จะทำอะไรต่อ'],
    what: 'มันคืออะไร เล่าแบบง่ายๆ',
    picture: 'ลองนึกภาพแบบนี้',
    problem: 'ปัญหา', does: 'มันช่วยอะไร', now: 'ตอนนี้ถึงไหนแล้ว',
    done: 'ผมทำอะไรไป แล้วได้อะไรกลับมา?',
    did: 'สิ่งที่ทำ', got: 'ผลที่ได้',
    tried: 'ลองอะไรมาบ้าง แล้วได้ผลไหม?',
    remember: 'สรุปสั้นๆ',
    deeper: 'ข้างในทำงานยังไง?',
    line: 'จากตรงนี้ไปเป็นเรื่องเทคนิค',
    words: 'คำที่จะเจอข้างล่าง',
    with: 'สร้างด้วย',
    skip: 'ข้ามไปดูว่าจะทำอะไรต่อ'
  }
})

const IDS = ['what', 'done', 'tried', 'deeper', 'next']

const parts = computed(() => [
  {label: copy.value.problem, text: props.story.problem},
  {label: copy.value.does, text: props.story.does},
  {label: copy.value.now, text: props.story.now}
])
</script>

<template>
  <div class="st">
    <nav :aria-label="copy.guide" class="st__guide">
      <span aria-hidden="true" class="st__guide-title">{{ copy.guide }}</span>
      <ol>
        <li v-for="(label, i) in copy.nav" :key="label">
          <a :href="`#${IDS[i]}`" @click="jump($event, IDS[i])"><b aria-hidden="true">{{ i + 1 }}</b>{{ label }}</a>
        </li>
      </ol>
    </nav>

    <section id="what" :data-flow-section="copy.nav[0]" class="st__section st__section--first" tabindex="-1">
      <h2 v-reveal:words="{ each: 0.07 }" class="st__h">{{ copy.what }}</h2>

      <aside v-reveal="{ y: 22 }" class="st__call">
        <strong>{{ copy.picture }}</strong>
        <p>{{ story.analogy }}</p>
      </aside>

      <dl v-reveal:stagger="{ each: 0.12, y: 24 }" class="st__parts">
        <div v-for="p in parts" :key="p.label">
          <dt>{{ p.label }}</dt>
          <dd>{{ p.text }}</dd>
        </div>
      </dl>

      <ul v-if="story.facts?.length" v-reveal:stagger="{ each: 0.08, y: 18 }" class="st__facts">
        <li v-for="f in story.facts" :key="f.label">
          <strong>{{ f.value }}</strong>
          <span>{{ f.label }}</span>
        </li>
      </ul>

      <div v-if="$slots.default" class="st__show">
        <slot/>
      </div>
    </section>

    <section id="done" :data-flow-section="copy.nav[1]" class="st__section" tabindex="-1">
      <h2 v-reveal:words="{ each: 0.07 }" class="st__h">{{ copy.done }}</h2>

      <ol class="st__done">
        <li v-for="d in story.done" :key="d.did" v-reveal="{ y: 24 }">
          <div class="st__did">
            <span class="st__tag">{{ copy.did }}</span>
            <p>{{ d.did }}</p>
            <small v-if="d.tech">{{ d.tech }}</small>
          </div>
          <span aria-hidden="true" class="st__arrow">
            <svg viewBox="0 0 24 24"><path d="M4 12h15"/><path d="m13.5 6.5 5.5 5.5-5.5 5.5"/></svg>
          </span>
          <div class="st__got">
            <span class="st__tag">{{ copy.got }}</span>
            <p>{{ d.got }}</p>
          </div>
        </li>
      </ol>
    </section>

    <section id="tried" :data-flow-section="copy.nav[2]" class="st__section" tabindex="-1">
      <h2 v-reveal:words="{ each: 0.07 }" class="st__h">{{ copy.tried }}</h2>

      <p v-if="story.noTrials" v-reveal="{ y: 20 }" class="st__none">{{ story.noTrials }}</p>
      <TrialList v-if="story.trials.length" :trials="story.trials"/>

      <aside v-if="story.takeaway" v-reveal="{ y: 22 }" class="st__call">
        <strong>{{ copy.remember }}</strong>
        <p>{{ story.takeaway }}</p>
      </aside>
    </section>

    <section id="deeper" :data-flow-section="copy.nav[3]" class="st__section st__line" tabindex="-1">
      <p class="st__kicker">{{ copy.line }}</p>
      <h2 class="st__h">{{ copy.deeper }}</h2>
      <p class="st__lead">{{ story.deeper.lead }}</p>

      <template v-if="story.deeper.terms?.length">
        <h3 class="st__sub">{{ copy.words }}</h3>
        <dl class="st__terms">
          <div v-for="t in story.deeper.terms" :key="t.term">
            <dt>{{ t.term }}</dt>
            <dd>{{ t.plain }}</dd>
          </div>
        </dl>
      </template>

      <p v-if="story.deeper.builtWith" class="st__with"><strong>{{ copy.with }}</strong> {{ story.deeper.builtWith }}</p>

      <a class="st__skip" href="#next" @click="jump($event, 'next')">
        {{ copy.skip }}
        <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 4v15"/><path d="m6.5 13.5 5.5 5.5 5.5-5.5"/></svg>
      </a>
    </section>
  </div>
</template>

<style scoped>
.st {
  color: var(--ink);
}

.st__section {
  margin-top: 4.5rem;
  scroll-margin-top: 6rem;
}

.st__section--first {
  margin-top: 2.5rem;
}

.st__section:focus {
  outline: none;
}

.st__h {
  margin: 0 0 1.25rem;
  font-size: 1.5rem;
  line-height: 1.35;
  font-weight: 600;
  letter-spacing: 0;
  text-wrap: balance;
}

/* ---- the order of the page, said up front ------------------------------- */

.st__guide {
  margin-top: 1.5rem;
}

.st__guide-title {
  display: block;
  margin-bottom: 0.6rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--ink-dim);
}

.st__guide ol {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.st__guide a {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  min-height: 2.75rem;
  padding: 0.35rem 0.95rem 0.35rem 0.45rem;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: var(--surface);
  color: var(--ink-2);
  font-size: 0.9rem;
  font-weight: 500;
  text-decoration: none;
  transition: border-color 0.2s ease, color 0.2s ease;
}

.st__guide a:hover {
  border-color: var(--accent-solid);
  color: var(--accent-text);
}

.st__guide b {
  display: grid;
  place-items: center;
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 999px;
  background: var(--accent-fill);
  color: var(--accent-text-strong);
  font-size: 0.8rem;
}

/* ---- the sentence worth keeping ----------------------------------------- */

.st__call {
  margin: 0;
  padding: 1.25rem 1.4rem;
  border-radius: 0.75rem;
  background: var(--accent-fill-soft);
  border: 1px solid var(--accent-line);
}

.st__call strong {
  display: block;
  margin-bottom: 0.35rem;
  font-size: 0.85rem;
  color: var(--accent-text);
}

.st__call p {
  margin: 0;
  max-width: 46rem;
  font-size: 1.1rem;
  line-height: 1.7;
  color: var(--ink);
}

/* ---- problem, help, status ---------------------------------------------- */

.st__parts {
  display: grid;
  gap: 1.5rem;
  margin: 2rem 0 0;
}

.st__parts dt {
  margin-bottom: 0.4rem;
  font-weight: 600;
  color: var(--ink);
}

.st__parts dd {
  margin: 0;
  line-height: 1.75;
  color: var(--ink-2);
}

.st__facts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr));
  gap: 1.25rem;
  margin: 2rem 0 0;
  padding: 1.25rem 0 0;
  border-top: 1px solid var(--border);
  list-style: none;
}

.st__facts strong {
  display: block;
  font-size: 1.6rem;
  line-height: 1.25;
  font-variant-numeric: tabular-nums;
  color: var(--accent-link);
}

.st__facts span {
  display: block;
  margin-top: 0.2rem;
  font-size: 0.88rem;
  line-height: 1.55;
  color: var(--ink-muted);
}

.st__show {
  display: grid;
  gap: 2rem;
  margin-top: 2.25rem;
}

.st__show > * {
  min-width: 0;
}

/* ---- did, then got ------------------------------------------------------- */

.st__done {
  display: grid;
  gap: 1rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.st__done li {
  display: grid;
  gap: 0.75rem;
  padding: 1.25rem;
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  background: var(--surface);
}

.st__tag {
  display: block;
  margin-bottom: 0.3rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-dim);
}

.st__got .st__tag {
  color: var(--accent-text);
}

.st__done p {
  margin: 0;
  line-height: 1.7;
  color: var(--ink-2);
}

.st__got p {
  color: var(--ink);
  font-weight: 500;
}

.st__did small {
  display: block;
  margin-top: 0.45rem;
  font-size: 0.8rem;
  color: var(--ink-dim);
}

.st__arrow {
  width: 1.4rem;
  height: 1.4rem;
  transform: rotate(90deg);
}

.st svg {
  display: block;
  width: 100%;
  height: 100%;
  fill: none;
  stroke: var(--accent-icon);
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.st__none {
  margin: 0;
  max-width: 46rem;
  line-height: 1.75;
  color: var(--ink-2);
}

#tried .st__call {
  margin-top: 1.5rem;
}

/* ---- where the technical half begins ------------------------------------ */

.st__line {
  padding: 1.75rem 1.4rem;
  border-radius: 0.75rem;
  background: var(--surface-well);
}

.st__line .st__h {
  margin-bottom: 0.6rem;
}

.st__kicker {
  margin: 0 0 0.4rem;
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--warn-text);
}

.st__lead {
  margin: 0;
  max-width: 46rem;
  line-height: 1.75;
  color: var(--ink-2);
}

.st__sub {
  margin: 1.75rem 0 0.9rem;
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0;
}

.st__terms {
  display: grid;
  gap: 1rem 2rem;
  margin: 0;
}

.st__terms dt {
  font-weight: 600;
  color: var(--ink);
}

.st__terms dd {
  margin: 0.15rem 0 0;
  font-size: 0.95rem;
  line-height: 1.65;
  color: var(--ink-muted);
}

.st__with {
  margin: 1.5rem 0 0;
  font-size: 0.9rem;
  line-height: 1.7;
  color: var(--ink-muted);
}

.st__with strong {
  margin-right: 0.35rem;
  color: var(--ink-2);
}

.st__skip {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  min-height: 2.75rem;
  margin-top: 1rem;
  font-weight: 600;
  color: var(--accent-link);
}

.st__skip:hover {
  text-decoration: underline;
}

.st__skip svg {
  width: 1.1rem;
  height: 1.1rem;
}

@media (min-width: 768px) {
  .st__h {
    font-size: 1.875rem;
  }

  .st__parts {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 2rem;
  }

  .st__done li {
    grid-template-columns: minmax(0, 1fr) 1.5rem minmax(0, 1fr);
    gap: 1.5rem;
    padding: 1.35rem 1.6rem;
  }

  .st__arrow {
    align-self: center;
    transform: none;
  }

  .st__terms {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .st__line {
    padding: 2.25rem;
  }
}
</style>
