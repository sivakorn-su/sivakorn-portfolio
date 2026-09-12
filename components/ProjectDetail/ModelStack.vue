<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import gsap from 'gsap'
import {usePlayInView} from '~/composables/usePlayInView'

/**
 * Everything that is actually running, named. Read off requirements.txt and
 * models.py in the Space rather than described from memory, because "uses
 * Whisper" tells a reader nothing they can check.
 *
 * The second half is the fallback ladder: the transcriber is asked for the
 * largest model first and walks down the list until one loads, which is what
 * lets the same image serve on a machine that cannot hold the big one.
 */

type Row = { icon: string; name: string; role: string; kind?: 'model' | 'lib' }

const LAYERS: { stage: string; rows: Row[] }[] = [
  {
    stage: 'Getting the audio out',
    rows: [
      {icon: 'film', name: 'moviepy 1.0.3', role: 'pulls the audio track out of a video file', kind: 'lib'},
      {icon: 'wave', name: 'librosa · soundfile · pydub', role: 'resample to 16 kHz mono, normalise', kind: 'lib'}
    ]
  },
  {
    stage: 'Working out who spoke',
    rows: [
      {icon: 'people', name: 'pyannote/speaker-diarization-3.1', role: 'turns, and who took them'},
      {icon: 'split', name: 'pyannote/overlapped-speech-detection', role: 'the stretches with more than one voice'}
    ]
  },
  {
    stage: 'Pulling overlaps apart',
    rows: [
      {icon: 'split', name: 'Asteroid ConvTasNet', role: 'one mixed waveform into separate streams', kind: 'lib'},
      {icon: 'people', name: 'pyannote/wespeaker-voxceleb-resnet34-LM', role: 'matches each stream back to a voice'},
      {icon: 'people', name: 'SpeechBrain', role: 'the embedding fallback when WeSpeaker will not load', kind: 'lib'}
    ]
  },
  {
    stage: 'Turning speech into text',
    rows: [
      {icon: 'mic', name: 'faster-whisper 1.1.1 · large-v3', role: 'the local default, float16 on GPU'},
      {icon: 'cloud', name: 'Together · openai/whisper-large-v3', role: 'the hosted alternative, off by default'}
    ]
  },
  {
    stage: 'Making the Thai readable',
    rows: [
      {icon: 'lang', name: 'PyThaiNLP 5.1.2', role: 'Thai tokenisation and normalisation', kind: 'lib'},
      {icon: 'chip', name: 'DeepSeek-V3 · via Together', role: 'picks the best transcription and fixes spelling; also writes the summary'}
    ]
  },
  {
    stage: 'Serving it',
    rows: [
      {icon: 'server', name: 'FastAPI 0.104 · uvicorn', role: 'async upload, health, docs and a browser UI', kind: 'lib'},
      {icon: 'retry', name: 'tenacity · backoff', role: 'retries around everything that talks to a network', kind: 'lib'}
    ]
  }
]

const LADDER = ['large-v3', 'large-v3-turbo', 'large-v2', 'large', 'medium', 'small', 'tiny']

type Prim =
    | { t: 'path'; d: string }
    | { t: 'circle'; cx: number; cy: number; r: number }
    | { t: 'line'; x1: number; y1: number; x2: number; y2: number }

const ICONS: Record<string, Prim[]> = {
  film: [
    {t: 'path', d: 'M3 5.5h18v13H3z'},
    {t: 'line', x1: 7.5, y1: 5.5, x2: 7.5, y2: 18.5},
    {t: 'line', x1: 16.5, y1: 5.5, x2: 16.5, y2: 18.5},
    {t: 'line', x1: 3, y1: 12, x2: 21, y2: 12}
  ],
  wave: [
    {t: 'line', x1: 4, y1: 10, x2: 4, y2: 14},
    {t: 'line', x1: 8, y1: 6, x2: 8, y2: 18},
    {t: 'line', x1: 12, y1: 3.5, x2: 12, y2: 20.5},
    {t: 'line', x1: 16, y1: 7.5, x2: 16, y2: 16.5},
    {t: 'line', x1: 20, y1: 10, x2: 20, y2: 14}
  ],
  people: [
    {t: 'circle', cx: 8.5, cy: 8, r: 3.2},
    {t: 'circle', cx: 16.5, cy: 9, r: 2.4},
    {t: 'path', d: 'M2.5 19.5c0-3.4 2.7-5.4 6-5.4s6 2 6 5.4'},
    {t: 'path', d: 'M15 14.4c3 .2 6.5 1.5 6.5 5.1'}
  ],
  split: [
    {t: 'path', d: 'M3 12h5'},
    {t: 'path', d: 'M8 12c4 0 4-6 8-6h5'},
    {t: 'path', d: 'M8 12c4 0 4 6 8 6h5'},
    {t: 'path', d: 'M18 3.5 21.5 6 18 8.5'},
    {t: 'path', d: 'M18 15.5 21.5 18 18 20.5'}
  ],
  mic: [
    {t: 'path', d: 'M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3z'},
    {t: 'path', d: 'M5.5 11a6.5 6.5 0 0 0 13 0'},
    {t: 'line', x1: 12, y1: 17.5, x2: 12, y2: 21}
  ],
  cloud: [
    {t: 'path', d: 'M7 18.5a4.5 4.5 0 0 1-.6-8.96A5.5 5.5 0 0 1 17.2 9.2 4.15 4.15 0 0 1 17 18.5z'}
  ],
  lang: [
    {t: 'path', d: 'M3 6h11'},
    {t: 'line', x1: 8.5, y1: 3.5, x2: 8.5, y2: 6},
    {t: 'path', d: 'M11.5 6c0 5-3.5 8.5-8 10'},
    {t: 'path', d: 'M6 10.5c1.5 3 3.6 4.8 6.5 5.8'},
    {t: 'path', d: 'M13 20.5 17 10l4 10.5'},
    {t: 'line', x1: 14.5, y1: 17, x2: 19.5, y2: 17}
  ],
  chip: [
    {t: 'path', d: 'M6.5 6.5h11v11h-11z'},
    {t: 'path', d: 'M10 10h4v4h-4z'},
    {t: 'line', x1: 9.5, y1: 6.5, x2: 9.5, y2: 3.5},
    {t: 'line', x1: 14.5, y1: 6.5, x2: 14.5, y2: 3.5},
    {t: 'line', x1: 9.5, y1: 17.5, x2: 9.5, y2: 20.5},
    {t: 'line', x1: 14.5, y1: 17.5, x2: 14.5, y2: 20.5},
    {t: 'line', x1: 6.5, y1: 9.5, x2: 3.5, y2: 9.5},
    {t: 'line', x1: 17.5, y1: 14.5, x2: 20.5, y2: 14.5}
  ],
  server: [
    {t: 'path', d: 'M3.5 4.5h17v6h-17z'},
    {t: 'path', d: 'M3.5 13.5h17v6h-17z'},
    {t: 'line', x1: 7, y1: 7.5, x2: 7.2, y2: 7.5},
    {t: 'line', x1: 7, y1: 16.5, x2: 7.2, y2: 16.5}
  ],
  retry: [
    {t: 'path', d: 'M20 12a8 8 0 1 1-2.6-5.9'},
    {t: 'path', d: 'M20.5 3v4.5H16'}
  ]
}

const root = ref<HTMLElement | null>(null)
let tl: gsap.core.Timeline | null = null

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

const q = () => (root.value ? gsap.utils.selector(root.value) : null)

const prime = () => {
  const sel = q()
  if (!sel || reduced()) return
  gsap.set(sel('.mk-row'), {autoAlpha: 0, x: -14})
  gsap.set(sel('.mk-rung'), {autoAlpha: 0, y: 8})
}

const play = () => {
  const sel = q()
  if (!sel) return
  tl?.kill()

  if (reduced()) {
    gsap.set([sel('.mk-row'), sel('.mk-rung')], {clearProps: 'all'})
    return
  }

  prime()
  tl = gsap.timeline()
  tl.to(sel('.mk-row'), {autoAlpha: 1, x: 0, duration: 0.4, stagger: 0.05, ease: 'power2.out'})
    .to(sel('.mk-rung'), {autoAlpha: 1, y: 0, duration: 0.3, stagger: 0.06, ease: 'back.out(1.6)'}, '>-0.3')
}

usePlayInView(root, play, prime)

onBeforeUnmount(() => tl?.kill())
</script>

<template>
  <figure ref="root" class="mk">
    <div v-for="layer in LAYERS" :key="layer.stage" class="mk__layer">
      <p class="mk__stage">{{ layer.stage }}</p>
      <div class="mk__rows">
        <div v-for="row in layer.rows" :key="row.name" class="mk-row">
          <span aria-hidden="true" class="mk__icon">
            <svg viewBox="0 0 24 24">
              <template v-for="(p, pi) in (ICONS[row.icon] ?? [])" :key="pi">
                <path v-if="p.t === 'path'" :d="p.d"/>
                <circle v-else-if="p.t === 'circle'" :cx="p.cx" :cy="p.cy" :r="p.r"/>
                <line v-else :x1="p.x1" :x2="p.x2" :y1="p.y1" :y2="p.y2"/>
              </template>
            </svg>
          </span>
          <span class="mk__body">
            <code class="mk__name">{{ row.name }}</code>
            <em class="mk__role">{{ row.role }}</em>
          </span>
          <span :class="['mk__kind', row.kind === 'lib' && 'is-lib']">{{ row.kind === 'lib' ? 'library' : 'model' }}</span>
        </div>
      </div>
    </div>

    <div class="mk__ladder">
      <p class="mk__stage">If the big one will not load</p>
      <p class="mk__ladder-note">
        The transcriber asks for each of these in turn and keeps the first that loads, so the same container
        serves on a machine that cannot hold the largest.
      </p>
      <ol class="mk__rungs">
        <li v-for="(m, i) in LADDER" :key="m" :class="['mk-rung', i === 0 && 'is-first']">
          <span class="mk__rung-n">{{ i + 1 }}</span>{{ m }}
        </li>
      </ol>
    </div>

    <figcaption class="mk__note">
      One pin in <code>requirements.txt</code> is load-bearing:
      <code>huggingface_hub&lt;0.20</code>. pyannote.audio still calls <code>use_auth_token</code>, which that
      release removed, so an unpinned install builds fine and then fails to authenticate at model load.
    </figcaption>
  </figure>
</template>

<style scoped>
.mk {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 1.25rem;
  margin: 0;
}

.mk__layer + .mk__layer {
  margin-top: 1.35rem;
}

.mk__stage {
  margin: 0 0 0.55rem;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #9ca3af;
  font-weight: 600;
}

.mk__rows {
  display: grid;
  gap: 0.45rem;
}

.mk-row {
  display: grid;
  grid-template-columns: 2.4rem 1fr auto;
  align-items: center;
  gap: 0.8rem;
  padding: 0.55rem 0.7rem;
  border: 1px solid #f1f1f6;
  border-radius: 0.55rem;
  background: #fcfcfe;
}

.mk__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.4rem;
  height: 2.4rem;
  border-radius: 0.5rem;
  background: #f5f3ff;
}

.mk__icon svg {
  width: 1.35rem;
  height: 1.35rem;
  fill: none;
  stroke: #7c3aed;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.mk__body {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  min-width: 0;
}

.mk__name {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.82rem;
  color: #111827;
  word-break: break-word;
}

.mk__role {
  font-style: normal;
  font-size: 0.78rem;
  color: #6b7280;
}

.mk__kind {
  font-size: 0.66rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  font-weight: 600;
  color: #6d28d9;
  background: #f5f3ff;
  border-radius: 999px;
  padding: 0.16rem 0.5rem;
  white-space: nowrap;
}

.mk__kind.is-lib {
  color: #9ca3af;
  background: #f4f4f7;
}

/* the fallback ladder */
.mk__ladder {
  margin-top: 1.6rem;
  padding-top: 1.2rem;
  border-top: 1px solid #f3f4f6;
}

.mk__ladder-note {
  margin: 0 0 0.8rem;
  font-size: 0.82rem;
  line-height: 1.6;
  color: #4b5563;
}

.mk__rungs {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.mk-rung {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  color: #6b7280;
  background: #f7f7fa;
  border: 1px solid #eef0f3;
  border-radius: 999px;
  padding: 0.28rem 0.65rem;
}

.mk-rung.is-first {
  color: #111827;
  background: #fffbeb;
  border-color: #fde68a;
  font-weight: 600;
}

.mk__rung-n {
  font-size: 0.66rem;
  color: #c4b5fd;
  font-weight: 700;
}

.mk-rung.is-first .mk__rung-n {
  color: #d97706;
}

.mk__note {
  margin-top: 1.3rem;
  padding-top: 1rem;
  border-top: 1px solid #f3f4f6;
  font-size: 0.82rem;
  line-height: 1.65;
  color: #4b5563;
}

.mk__note code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  background: #f5f3ff;
  border-radius: 0.3rem;
  padding: 0.05rem 0.3rem;
  color: #6d28d9;
}

@media (max-width: 640px) {
  .mk {
    padding: 1rem;
  }

  .mk-row {
    grid-template-columns: 2.1rem 1fr;
    row-gap: 0.3rem;
  }

  .mk__kind {
    grid-column: 2;
    justify-self: start;
  }
}
</style>
