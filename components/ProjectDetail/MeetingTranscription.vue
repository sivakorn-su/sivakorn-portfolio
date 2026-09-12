<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import OverlapBranch from '~/components/ProjectDetail/OverlapBranch.vue'
import ModelStack from '~/components/ProjectDetail/ModelStack.vue'
import TranscriptLine from '~/components/ProjectDetail/TranscriptLine.vue'
import EngineeringCalls from '~/components/ProjectDetail/EngineeringCalls.vue'

/**
 * Written from the Space's own source rather than from memory: README.md,
 * config.py and models.py in sivakorn-su/project-voice-diarzation. The GitHub
 * mirror is not publicly readable, so nothing here comes from it.
 */

const pipeline = [
  {
    icon: 'chat', tag: 'Upload',
    title: 'A recording arrives',
    body: 'Audio or video, up to a gigabyte by default, resampled to 16 kHz mono and normalised before anything else looks at it.'
  },
  {
    icon: 'search', tag: 'pyannote',
    title: 'Who spoke, and when',
    body: 'pyannote/speaker-diarization-3.1 marks the turns. A second pipeline, overlapped-speech-detection, marks the stretches where two people are talking at once — a separate question, asked separately.'
  },
  {
    icon: 'braces', tag: 'Branching',
    title: 'The timeline splits in two',
    body: 'Clean turns and overlapping ones stop being the same problem here, and take different routes through the rest of the system.'
  },
  {
    icon: 'vector', tag: 'Whisper',
    title: 'Speech becomes text',
    body: 'faster-whisper 1.1.1 runs large-v3 in float16, walking down a seven-model fallback chain when a machine cannot hold it. A Together-hosted whisper-large-v3 can serve instead, off by default so nobody spends money by accident.'
  },
  {
    icon: 'prompt', tag: 'Stitching',
    title: 'Put back in order',
    body: 'Both routes rejoin on one timeline, each line carrying its speaker, its span, its confidence, and whether it came from an overlap.'
  },
  {
    icon: 'chip', tag: 'LLM',
    title: 'Thai is tidied last',
    body: 'PyThaiNLP handles tokenisation, then DeepSeek-V3 picks the clearest of several candidate transcriptions and fixes only the misspellings — after the timing is settled, so nothing shifts under the timestamps.'
  }
]
</script>

<template>
  <div class="py-12 lg:py-24 text-black">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" data-flow-section="The system">
      <section v-reveal="{ y: 40 }" class="bg-white rounded-lg border border-gray-100 p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-purple-600 mb-3">
          FastAPI · pyannote · faster-whisper · Asteroid · WeSpeaker · DeepSeek-V3 · Docker
        </p>
        <h1 class="text-3xl md:text-4xl font-bold text-gray-900 mb-6">
          Meeting Transcription &amp; Speaker Diarization
        </h1>
        <p class="text-gray-700 leading-relaxed mb-4">
          A meeting recording goes in; a transcript comes back with every line attributed to a speaker, timed,
          scored for confidence, and readable in Thai. The work is not the transcription — a model does that.
          The work is everything around it: deciding who was speaking, handling the moments when that question
          has two answers at once, and keeping the timing honest while the text is cleaned up.
        </p>
        <p class="text-gray-600 text-sm leading-relaxed">
          Runs as a FastAPI service in a Docker container on Hugging Face Spaces, with a browser UI, a health
          endpoint, and generated API docs. Nineteen languages, auto-detection included.
        </p>
      </section>
    </div>

    <section class="mt-14" data-flow-section="From recording to transcript">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          From recording to transcript
        </h2>
        <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
          Six stops, in order. Only one of them is the transcription step — the rest are what make its output
          usable.
        </p>
      </div>
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <JourneyPath :pace="56" :stops="pipeline" hint="Scroll, and follow the recording"/>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Talking over each other">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        When two people talk at once
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        This is the part that made the project worth building. In a real meeting people interrupt each other,
        and a single waveform then holds two voices with one speaker label attached to it.
      </p>
      <OverlapBranch/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What is running">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        What is actually running
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        "Uses Whisper" is not a description anyone can check. This is every model and library the container
        loads, in the order the audio meets them, read off the Space's own requirements and loader.
      </p>
      <ModelStack/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What comes back">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        What comes back
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Every line carries enough context to be checked rather than trusted, and the run reports on itself.
      </p>

      <TranscriptLine/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The calls I made">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        The work is not the model
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Nothing here was trained. Every model in this system was already finished and published by someone
        else, and downloading them is the easy part — a few lines each. The work is what you do with what they
        hand back, and in each of these four the first instinct is the wrong one.
      </p>
      <EngineeringCalls/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What I built">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
        What I built
      </h2>

      <div v-reveal:stagger="{ each: 0.14, y: 32 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The pipeline</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>Built the whole six-stage path as an asynchronous FastAPI service, from upload through to export.</li>
            <li>Split the timeline on overlap detection and gave each kind of segment its own route, with source
              separation and voice matching on the harder one.
            </li>
            <li>Put Thai correction after stitching rather than before, so cleaning the text cannot disturb the
              timings it is attached to.
            </li>
          </ul>
        </article>

        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">Making it run anywhere</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>Gave the transcriber a fallback chain, so a machine that cannot hold large-v3 still serves rather
              than failing to start.
            </li>
            <li>Made the backend swappable between a local Whisper and a hosted one, with the local default
              chosen so nobody spends money by accident.
            </li>
            <li>Containerised it for a read-only Space filesystem: caches redirected, thread counts pinned, and
              an upload ceiling that is configurable rather than assumed.
            </li>
          </ul>
        </article>
      </div>

      <p v-reveal="{ y: 20 }" class="text-sm text-gray-500 mt-8">
        Live on Hugging Face Spaces as
        <a class="text-purple-600 hover:underline"
           href="https://huggingface.co/spaces/sivakorn-su/project-voice-diarzation"
           rel="noopener noreferrer" target="_blank">sivakorn-su/project-voice-diarzation</a>. Apache-2.0.
      </p>
    </section>
  </div>
</template>
