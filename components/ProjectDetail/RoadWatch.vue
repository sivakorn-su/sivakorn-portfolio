<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import ProjectHero from '~/components/ProjectDetail/ProjectHero.vue'
import ScrollSteps from '~/components/ProjectDetail/ScrollSteps.vue'
import ParallaxBlobs from '~/components/ProjectDetail/ParallaxBlobs.vue'
import DashcamTracker from '~/components/ProjectDetail/DashcamTracker.vue'
import CaseReview from '~/components/ProjectDetail/CaseReview.vue'

/**
 * Written from the roadwatch-poc folder (README, code and tests) on the
 * claude/bangkok-food-delivery-af3xqy branch of this repository. The terminal
 * output in the walkthrough is a simplified sample of each step's shape.
 */

const sourceUrl = 'https://github.com/sivakorn-su/sivakorn-portfolio/tree/claude/bangkok-food-delivery-af3xqy/roadwatch-poc'

const steps = [
  {
    tag: 'Input', file: 'terminal',
    title: 'A dashcam clip, and GPS if there is one',
    body: 'Any front-camera clip, plus an optional GPX or NMEA log. The start time comes from the file name most dashcams use, read as Bangkok time, or from a flag.',
    lines: ['$ python -m roadwatch scan 2026_0924_081500_F.MP4 \\', '      --gps ride.gpx', '', 'start time  2026-09-24 08:15:00 +07:00', 'gps points  loaded from GPX', 'rules       missing_plate, black_smoke,', '            crosswalk_no_yield']
  },
  {
    tag: 'YOLO11 + ByteTrack', file: 'detector (sample frame)',
    title: 'Detect and follow every road user',
    body: 'A stock COCO YOLO11 model finds cars, motorcycles, buses, trucks and people, and ByteTrack keeps each one under the same id across frames, so a rule can reason about a vehicle rather than a single frame.',
    lines: ['frame 0124', '  track #4   motorcycle  0.91', '  track #7   car         0.88', '  track #12  car         0.93', '', 'model yolo11n.pt (~5 MB, CPU is enough)']
  },
  {
    tag: 'Rules', file: 'roadwatch/rules/missing_plate.py',
    title: 'Pluggable rules flag candidates',
    body: 'Each rule is a small class with update(frame) and finalize(). It watches the tracks and raises a candidate only when the pattern holds over several frames, not on one noisy detection.',
    lines: ['class MissingPlate(Rule):', '    def update(self, frame): …', '    def finalize(self): …', '', '# track #12: seen clearly, many frames', '# plate found in none of them', '→ candidate case']
  },
  {
    tag: 'Evidence', file: 'out/cases/<case>/',
    title: 'One folder per case',
    body: 'An annotated snapshot, crops of the vehicle and its plate, a short H.264 clip around the moment, and case.json with the rule, the time and the GPS position.',
    lines: ['snapshot.jpg', 'vehicle.jpg', 'plate.jpg', 'clip.mp4', 'case.json', '', '# out/ is gitignored: plates and faces', '# are personal data under PDPA']
  },
  {
    tag: 'Human review', file: 'terminal',
    title: 'A person decides, every time',
    body: 'A local review page lists the cases. A reviewer approves or rejects each one, types the plate, copies the report text, and later records whether the report led anywhere. Nothing is ever reported automatically.',
    lines: ['$ python -m roadwatch review', '→ http://127.0.0.1:8000', '', 'approve / not a case', 'type the plate', 'copy report text', 'outcome → CSV']
  }
]

const rules = [
  {
    name: 'Missing or covered plate',
    how: 'A vehicle seen clearly over many frames, with no plate found on it in any of them.',
    status: 'Works with a good plate model',
    icon: '🪪'
  },
  {
    name: 'Black smoke',
    how: 'A dark, colourless region behind a bus or truck that is blurrier than the road, held over several frames.',
    status: 'Heuristic, needs tuning on real clips',
    icon: '💨'
  },
  {
    name: 'Not yielding at a crossing',
    how: 'Zebra stripes found in the frame, a person on them, and another vehicle driving through at the same time.',
    status: 'Heuristic, needs tuning on real clips',
    icon: '🚸'
  }
]

const next = [
  'Real Bangkok footage to tune each rule\'s thresholds',
  'A plate detector trained on Thai plates, labelled locally',
  'Thai plate OCR in place of typing it in',
  'More rules, such as uncovered truck loads'
]

const blobs = [
  {top: '3%', left: '68%', size: 420, color: '#fde68a', speed: -0.45},
  {top: '30%', left: '-12%', size: 380, color: '#c4b5fd', speed: 0.4},
  {top: '58%', left: '72%', size: 360, color: '#fecaca', speed: -0.35},
  {top: '82%', left: '-6%', size: 400, color: '#bfdbfe', speed: 0.3}
]
</script>

<template>
  <div class="rwp relative py-12 lg:py-24 text-ink">
    <ParallaxBlobs :blobs="blobs"/>
    <SectionProgress/>

    <div class="relative z-10">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" data-flow-section="The idea">
        <ProjectHero
            :kicker="['Python', 'YOLO11', 'ByteTrack', 'OpenCV', 'Flask', 'pytest']"
            :stats="[
              { value: 3, label: 'violation rules to start' },
              { value: 2, prefix: '~', suffix: '×', label: 'real time on a 4-core CPU' },
              { value: 5, label: 'frames per second analysed in the speed test' },
              { value: 0, label: 'reports sent automatically' }
            ]"
            title="RoadWatch: finding traffic violations in dashcam footage"
            variant="road">
          <p class="text-ink-2 leading-relaxed mb-4">
            Bangkok's fixed traffic cameras rarely catch the violations people see every day from the road: a
            plate taped over, a bus pouring black smoke, a car that drives through a zebra crossing while someone
            is on it. RoadWatch scans ordinary dashcam clips for those cases, packages the evidence, and hands
            each one to a person to review before anything is reported.
          </p>
          <p class="text-ink-muted text-sm leading-relaxed">
            A proof of concept. The number it exists to measure is not detection accuracy but how many reviewed
            reports actually lead to action.
            <a :href="sourceUrl" class="rwp-link" rel="noopener noreferrer" target="_blank">Source on GitHub →</a>
          </p>
        </ProjectHero>
      </div>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="From clip to case">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          From a clip to a reviewed case
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          Five stops, each shown as what it prints or writes (simplified samples). The model only proposes; the
          last stop is a person on purpose, because a wrong report lands on someone who did nothing wrong.
        </p>
        <ScrollSteps :steps="steps" hint="Keep scrolling: the clip moves through each stop"/>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The rules">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          Three rules to start
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          Chosen because fixed cameras seldom catch them, and each can be described as a pattern over tracked
          objects rather than a new model to train.
        </p>
        <div v-reveal:wipe class="mb-8">
          <DashcamTracker/>
        </div>
        <div v-reveal:stagger="{ each: 0.12, y: 28, clear: true }" class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <article v-for="r in rules" :key="r.name" class="rwp-card rounded-lg bg-surface-sunken p-6">
            <span aria-hidden="true" class="rwp-icon">{{ r.icon }}</span>
            <h3 class="text-lg font-semibold mb-3">{{ r.name }}</h3>
            <p class="text-ink-2 leading-relaxed text-sm mb-4">{{ r.how }}</p>
            <p class="text-xs font-semibold text-accent-link">{{ r.status }}</p>
          </article>
        </div>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The review loop">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          A person closes every case
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          The scanner writes evidence and stops. Everything after that, from approving to sending the report and
          recording what happened, belongs to the person reviewing.
        </p>
        <div v-reveal:wipe>
          <CaseReview/>
        </div>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Where it stands">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-6">
          Where it stands
        </h2>
        <div v-reveal:stagger="{ each: 0.12, y: 28, clear: true }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <article class="rwp-card rounded-lg bg-surface-sunken p-6">
            <h3 class="text-lg font-semibold mb-3">Honest status</h3>
            <p class="text-ink-2 leading-relaxed text-sm mb-4">
              Thresholds are tuned on synthetic frames and sample clips from abroad. Tests for the rules, GPS and
              the review page run on synthetic frames, with no model download.
            </p>
          </article>
          <article class="rwp-card rounded-lg bg-surface-sunken p-6">
            <h3 class="text-lg font-semibold mb-3">What comes next</h3>
            <ol v-reveal:stagger="{ each: 0.1, x: -16, y: 0 }" class="rwp-next">
              <li v-for="(n, i) in next" :key="n"><span>{{ i + 1 }}</span>{{ n }}</li>
            </ol>
          </article>
        </div>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What I built">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
          What I built
        </h2>

        <div v-reveal:stagger="{ each: 0.14, y: 32, clear: true }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <article class="rwp-card rounded-lg bg-surface-sunken p-6">
            <h3 class="text-xl font-semibold mb-4">The pipeline</h3>
            <ul v-reveal:stagger="{ each: 0.1, x: -16, y: 0 }" class="space-y-3 text-ink-2 leading-relaxed">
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

          <article class="rwp-card rounded-lg bg-surface-sunken p-6">
            <h3 class="text-xl font-semibold mb-4">The review loop</h3>
            <ul v-reveal:stagger="{ each: 0.1, x: -16, y: 0 }" class="space-y-3 text-ink-2 leading-relaxed">
              <li>A Flask review page to approve or reject each case, copy the report text, and record the
                outcome, with a CSV export to measure the real success rate.
              </li>
              <li>Privacy by default: plates and faces are personal data under Thailand's PDPA, so case output
                never enters the repository, and training data is meant to be labelled locally.
              </li>
              <li>Tests for the rules, GPS and the review page that run on synthetic frames, with no model
                download.
              </li>
            </ul>
          </article>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.rwp {
  overflow-x: clip;
}

.rwp-link {
  color: var(--accent-link);
  font-weight: 600;
  white-space: nowrap;
  display: inline-block;
  transition: transform 0.2s ease;
}

.rwp-link:hover {
  transform: translateX(4px);
  text-decoration: underline;
}

.rwp-card {
  position: relative;
  transition: transform 0.3s ease, box-shadow 0.3s ease, background 0.3s ease;
}

.rwp-card:hover {
  transform: translateY(-4px);
  background: var(--surface);
  box-shadow: 0 18px 36px -18px rgba(124, 58, 237, 0.45);
}

.rwp-icon {
  display: inline-block;
  font-size: 1.6rem;
  margin-bottom: 0.6rem;
  transition: transform 0.35s ease;
}

.rwp-card:hover .rwp-icon {
  transform: scale(1.2) rotate(-8deg);
}

.rwp-next {
  display: grid;
  gap: 0.6rem;
}

.rwp-next li {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  font-size: 0.92rem;
  color: var(--ink-2);
  line-height: 1.5;
}

.rwp-next li span {
  flex: none;
  width: 1.4rem;
  height: 1.4rem;
  border-radius: 999px;
  background: var(--accent-fill);
  color: var(--accent-text);
  font-size: 0.72rem;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
