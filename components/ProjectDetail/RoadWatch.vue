<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import DashcamTracker from '~/components/ProjectDetail/DashcamTracker.vue'
import CaseReview from '~/components/ProjectDetail/CaseReview.vue'
import CountUp from '~/components/ProjectDetail/CountUp.vue'

/**
 * Written from the roadwatch-poc folder (README, code and tests) on the
 * claude/bangkok-food-delivery-af3xqy branch of this repository.
 */

const sourceUrl = 'https://github.com/sivakorn-su/sivakorn-portfolio/tree/claude/bangkok-food-delivery-af3xqy/roadwatch-poc'

const pipeline = [
  {
    icon: 'chat', tag: 'Input',
    title: 'A dashcam clip, and GPS if there is one',
    body: 'Any front-camera clip, plus an optional GPX or NMEA log. The start time comes from the file name most dashcams use, read as Bangkok time, or from a flag.'
  },
  {
    icon: 'chip', tag: 'YOLO11 + ByteTrack',
    title: 'Detect and follow every road user',
    body: 'A stock COCO YOLO11 model finds cars, motorcycles, buses, trucks and people, and ByteTrack keeps each one under the same id across frames, so a rule can reason about a vehicle rather than a single frame.'
  },
  {
    icon: 'search', tag: 'Rules',
    title: 'Pluggable rules flag candidates',
    body: 'Each rule is a small class with update(frame) and finalize(). It watches the tracks and raises a candidate case only when the pattern holds over several frames, not on one noisy detection.'
  },
  {
    icon: 'braces', tag: 'Evidence',
    title: 'One folder per case',
    body: 'An annotated snapshot, a crop of the vehicle and of its plate, a short H.264 clip around the moment, and case.json with the time and GPS position.'
  },
  {
    icon: 'building', tag: 'Human review',
    title: 'A person decides, every time',
    body: 'A local review page lists the cases. A reviewer approves or rejects each one, types the plate, copies the report text, and later records whether the report paid out. Nothing is ever reported automatically.'
  }
]

const rules = [
  {
    name: 'Missing or covered plate',
    how: 'A vehicle seen clearly over many frames, with no plate found on it in any of them.',
    status: 'Works with a good plate model'
  },
  {
    name: 'Black smoke',
    how: 'A dark, colourless region behind a bus or truck that is blurrier than the road, held over several frames.',
    status: 'Heuristic, needs tuning on real clips'
  },
  {
    name: 'Not yielding at a crossing',
    how: 'Zebra stripes found in the frame, a person on them, and another vehicle driving through at the same time.',
    status: 'Heuristic, needs tuning on real clips'
  }
]
</script>

<template>
  <div class="py-12 lg:py-24 text-black">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" data-flow-section="The idea">
      <section v-reveal="{ y: 40 }" class="bg-white rounded-lg border border-gray-100 p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-purple-600 mb-3">
          Python · YOLO11 · ByteTrack · OpenCV · Flask · pytest
        </p>
        <h1 class="text-3xl md:text-4xl font-bold text-gray-900 mb-6">
          RoadWatch — finding traffic violations in dashcam footage
        </h1>
        <p class="text-gray-700 leading-relaxed mb-4">
          Bangkok's fixed traffic cameras rarely catch the violations people see every day from the road: a plate
          taped over, a bus pouring black smoke, a car that drives through a zebra crossing
          while someone is on it. RoadWatch scans ordinary dashcam clips for those cases, packages the evidence,
          and hands each one to a person to review before anything is reported.
        </p>
        <p class="text-gray-600 text-sm leading-relaxed">
          A proof of concept. It runs on a CPU with no GPU, and the number it exists to measure is not detection
          accuracy but how many reviewed reports actually lead to action.
          <a :href="sourceUrl" class="text-purple-600 hover:underline" rel="noopener noreferrer" target="_blank">
            Source on GitHub
          </a>
        </p>
      </section>
    </div>

    <section class="mt-14" data-flow-section="From clip to case">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          From a clip to a reviewed case
        </h2>
        <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
          Five stops. The model only proposes; the last stop is a person on purpose, because a wrong report lands
          on someone who did nothing wrong.
        </p>
      </div>
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <JourneyPath :pace="56" :stops="pipeline" hint="Scroll, and follow the clip"/>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The rules">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        Three rules to start
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Chosen because fixed cameras seldom catch them, and each can be described as a pattern over tracked
        objects rather than a new model to train.
      </p>
      <div class="mb-8">
        <DashcamTracker/>
      </div>
      <div v-reveal:stagger="{ each: 0.12, y: 28 }" class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <article v-for="r in rules" :key="r.name" class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-lg font-semibold mb-3">{{ r.name }}</h3>
          <p class="text-gray-700 leading-relaxed text-sm mb-4">{{ r.how }}</p>
          <p class="text-xs font-semibold text-purple-600">{{ r.status }}</p>
        </article>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The review loop">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        A person closes every case
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        The scanner writes evidence and stops. Everything after that, from approving to sending the report and
        recording what happened, belongs to the person reviewing.
      </p>
      <CaseReview/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Where it stands">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        Where it stands
      </h2>
      <div v-reveal:stagger="{ each: 0.12, y: 28 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-lg font-semibold mb-3">Speed</h3>
          <p class="text-4xl font-bold text-purple-600 mb-2">~<CountUp :value="2"/>× <span class="text-base font-medium text-gray-500">real time on a CPU</span></p>
          <p class="text-gray-700 leading-relaxed text-sm">
            On a 4-core CPU, analysing 5 frames per second of a 768×432 clip runs about twice as fast as real
            time. Full HD is slower; an NVIDIA GPU makes it much faster.
          </p>
        </article>
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-lg font-semibold mb-3">Honest status</h3>
          <p class="text-gray-700 leading-relaxed text-sm">
            Thresholds are tuned on synthetic frames and sample clips from abroad. Next come real Bangkok
            footage, a plate detector trained on Thai plates, and Thai plate OCR in place of typing it in.
          </p>
        </article>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What I built">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
        What I built
      </h2>

      <div v-reveal:stagger="{ each: 0.14, y: 32 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The pipeline</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>A command-line scanner on YOLO11 and ByteTrack with a pluggable rule interface, so a new
              violation is one class rather than a change to the pipeline.
            </li>
            <li>A plate finder with two back-ends: a trained YOLO plate model for production, and a colour and
              shape heuristic that needs no weights for the proof of concept.
            </li>
            <li>Time and GPS alignment from the clip's file name and GPX or NMEA logs, so every case carries
              when and where it happened.
            </li>
          </ul>
        </article>

        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The review loop</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>A Flask review page to approve or reject each case, copy the report text, and record the outcome,
              with a CSV export to measure the real success rate.
            </li>
            <li>Privacy by default: plates and faces are personal data under Thailand's PDPA, so case output never
              enters the repository, and training data is meant to be labelled locally.
            </li>
            <li>Tests for the rules, GPS and the review page that run on synthetic frames, with no model download.
            </li>
          </ul>
        </article>
      </div>
    </section>
  </div>
</template>
