<script lang="ts" setup>
import {computed} from 'vue'
import SectionProgress from '~/components/SectionProgress.vue'
import ProjectHero from '~/components/ProjectDetail/ProjectHero.vue'
import ScrollSteps from '~/components/ProjectDetail/ScrollSteps.vue'
import ParallaxBlobs from '~/components/ProjectDetail/ParallaxBlobs.vue'
import DashcamTracker from '~/components/ProjectDetail/DashcamTracker.vue'
import CaseReview from '~/components/ProjectDetail/CaseReview.vue'
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue'
import NextSteps from '~/components/ProjectDetail/NextSteps.vue'
import type {ProjectStory as Story} from '~/types/projectStory'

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

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'RoadWatch: finding traffic violations in dashcam footage',
    lead: 'Software that watches dashcam clips, points out possible traffic violations, and gathers the evidence for a person to check. It never reports anyone by itself.',
    source: 'Source on GitHub',
    stats: ['kinds of violation it looks for', 'faster than the clip itself, on a 4-core processor', 'automatic tests, all passing', 'reports sent without a person']
  },
  th: {
    title: 'RoadWatch: หาการทำผิดกฎจราจรจากกล้องหน้ารถ',
    lead: 'โปรแกรมที่ดูคลิปกล้องหน้ารถ ชี้จุดที่อาจทำผิดกฎจราจร แล้วรวบรวมหลักฐานให้คนตรวจ มันไม่เคยแจ้งความใครเอง',
    source: 'ดู source บน GitHub',
    stats: ['แบบของการทำผิดที่มันมองหา', 'เร็วกว่าความยาวคลิป บน CPU 4 core', 'test อัตโนมัติ ผ่านทั้งหมด', 'รายงานที่ส่งโดยไม่มีคนตรวจ']
  }
})

const stats = computed(() => [
  {value: 3, label: copy.value.stats[0]},
  {value: 2, prefix: '~', suffix: '×', label: copy.value.stats[1]},
  {value: 14, label: copy.value.stats[2]},
  {value: 0, label: copy.value.stats[3]}
])

const story = tm<Story>({
  en: {
    analogy: 'It is an assistant who watches hours of dashcam video for you and puts a sticky note on every moment worth a second look. You still decide.',
    problem: 'People in Bangkok see violations from their own car every day: a covered number plate, a bus pouring out black smoke, a driver who does not stop at a crossing. Fixed cameras rarely catch these.',
    does: 'It follows every vehicle and person through a clip, marks the moments that look like one of three violations, and saves the photo, the short clip and the time for each.',
    now: 'A proof of concept. It runs from start to finish, but it has only been tuned on computer-made pictures and sample clips from abroad. It is not proven on Bangkok streets.',
    done: [
      {did: 'Built a scanner that follows every road user through a clip.', got: 'Each possible case becomes a folder with a photo, a short clip and the time, plus the place if there is a GPS log.', tech: 'YOLO11 · ByteTrack · OpenCV'},
      {did: 'Made each violation its own small piece of code.', got: 'A new violation can be added without touching the rest.', tech: 'Python'},
      {did: 'Built a review page where a person approves or rejects each case.', got: 'Nothing is reported automatically, and what became of each report can be written down and counted.', tech: 'Flask'},
      {did: 'Kept evidence files out of the public code.', got: 'Number plates and faces, which are personal data, are not published with it.', tech: 'PDPA'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'used', chip: 'No',
        title: 'Does it need an expensive computer?',
        tried: 'Timed it on an ordinary 4-core processor, with no graphics card.',
        result: 'It ran about twice as fast as the clip, so 10 minutes of video takes about 5. Full HD is slower.',
        so: 'A normal computer is enough to try it.',
        basis: 'one 768×432 clip, looking at 5 pictures per second.'
      },
      {
        kind: 'measured', verdict: 'open', chip: 'Not proven on a real street',
        title: 'Do the rules work?',
        tried: 'Ran the automatic tests, which use computer-made pictures.',
        result: 'All 14 passed.',
        so: 'The logic does what I meant it to do. That does not yet show it is right on a real street.',
        basis: '14 tests covering the rules, the GPS and the review page, December 2026.'
      },
      {
        kind: 'choice',
        title: 'Why not report automatically?',
        obvious: 'Send every case it finds straight to the police.',
        trouble: 'The software can be wrong, and a wrong report lands on someone who did nothing.',
        instead: 'Stopped the software at the evidence. A person decides every time.'
      },
      {
        kind: 'choice',
        title: 'Which violations come first?',
        obvious: 'Start with the ones traffic cameras already look for.',
        trouble: 'That repeats work that is already being done.',
        instead: 'Picked three that fixed cameras rarely catch.'
      }
    ],
    takeaway: 'It can find a possible case and package it. How often it is right on a real Bangkok street is still unknown.',
    deeper: {
      lead: 'This half follows one clip through five steps, explains how each of the three rules decides, and shows the review page.',
      builtWith: 'Python · YOLO11 · ByteTrack · OpenCV · Flask · pytest',
      terms: [
        {term: 'Proof of concept', plain: 'A first version built to see whether an idea can work at all.'},
        {term: 'YOLO', plain: 'A ready-made AI model that finds cars, people and other things in a picture.'},
        {term: 'Tracking', plain: 'Knowing that the car in this picture is the same car as in the last one.'},
        {term: 'Rule', plain: 'A written description of what counts as a possible violation.'},
        {term: 'Threshold', plain: 'How sure the software must be before it raises its hand.'},
        {term: 'PDPA', plain: 'The Thai law that protects personal data.'}
      ]
    },
    nextLead: 'The first one comes before everything else. Without real footage, the rest is guesswork.',
    next: [
      {title: 'Collect real Bangkok footage and tune the rules on it', why: 'so far they have only been set with computer-made pictures and clips from abroad.'},
      {title: 'Teach it to find and read Thai number plates', why: 'today the reviewer has to type each plate in by hand.'},
      {title: 'Count how many reviewed reports lead to action', why: 'that is the number this project exists to measure, and there is no data yet.'},
      {title: 'Add more rules, such as uncovered loads, loud exhausts, and buses stopping away from the stop', why: 'each rule is a separate piece, so the list can grow once the first three are proven.'}
    ]
  },
  th: {
    analogy: 'เหมือนมีผู้ช่วยนั่งดูคลิปกล้องหน้ารถเป็นชั่วโมงๆ แทนเรา แล้วแปะโน้ตไว้ตรงจุดที่ควรดูซ้ำ ส่วนคนตัดสินใจยังเป็นเรา',
    problem: 'คนกรุงเทพฯ เห็นการทำผิดจากในรถตัวเองทุกวัน ทั้งป้ายทะเบียนที่ถูกปิด รถเมล์ควันดำ และรถที่ไม่หยุดให้คนข้ามทางม้าลาย ซึ่งกล้องที่ติดตายตัวแทบจับไม่ได้',
    does: 'ตามรถและคนทุกคันทุกคนในคลิป ทำเครื่องหมายตรงจุดที่ดูเหมือนทำผิดหนึ่งในสามแบบ แล้วเก็บภาพ คลิปสั้น และเวลาของแต่ละเคส',
    now: 'เป็นตัวทดลองแนวคิด ทำงานได้ครบตั้งแต่ต้นจนจบ แต่ปรับค่าด้วยภาพที่คอมพิวเตอร์สร้างกับคลิปตัวอย่างจากต่างประเทศเท่านั้น ยังไม่ได้พิสูจน์บนถนนกรุงเทพฯ',
    done: [
      {did: 'สร้างตัวสแกนที่ตามผู้ใช้ถนนทุกคนตลอดคลิป', got: 'แต่ละเคสกลายเป็นหนึ่งโฟลเดอร์ที่มีภาพ คลิปสั้น และเวลา พร้อมสถานที่ถ้ามีข้อมูล GPS', tech: 'YOLO11 · ByteTrack · OpenCV'},
      {did: 'แยกการทำผิดแต่ละแบบเป็นโค้ดชิ้นเล็กๆ ของตัวเอง', got: 'เพิ่มแบบใหม่ได้โดยไม่ต้องแตะส่วนอื่น', tech: 'Python'},
      {did: 'สร้างหน้าตรวจให้คนกดรับหรือไม่รับแต่ละเคส', got: 'ไม่มีอะไรถูกแจ้งอัตโนมัติ และจดไว้นับได้ว่าแต่ละเรื่องที่แจ้งไปจบยังไง', tech: 'Flask'},
      {did: 'กันไฟล์หลักฐานไว้นอกโค้ดสาธารณะ', got: 'ป้ายทะเบียนกับใบหน้าซึ่งเป็นข้อมูลส่วนตัว ไม่ถูกเผยแพร่ไปด้วย', tech: 'PDPA'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'used', chip: 'ไม่ต้อง',
        title: 'ต้องใช้คอมแพงๆ ไหม?',
        tried: 'จับเวลาบน CPU 4 core ธรรมดา ไม่ใช้การ์ดจอ',
        result: 'เร็วกว่าความยาวคลิปราวสองเท่า คลิป 10 นาทีจึงใช้เวลาราว 5 นาที แต่ถ้าเป็น Full HD จะช้ากว่านี้',
        so: 'คอมทั่วไปก็พอสำหรับทดลอง',
        basis: 'คลิป 768×432 หนึ่งคลิป ดู 5 ภาพต่อวินาที'
      },
      {
        kind: 'measured', verdict: 'open', chip: 'ยังไม่พิสูจน์บนถนนจริง',
        title: 'กฎที่เขียนไว้ใช้ได้จริงไหม?',
        tried: 'รัน test อัตโนมัติ ซึ่งใช้ภาพที่คอมพิวเตอร์สร้างขึ้น',
        result: 'ผ่านครบทั้ง 14 ข้อ',
        so: 'ตรรกะทำงานอย่างที่ตั้งใจ แต่ยังไม่ได้แปลว่าจะถูกบนถนนจริง',
        basis: 'test 14 ข้อ ครอบคลุมกฎ GPS และหน้าตรวจ เมื่อธันวาคม 2569'
      },
      {
        kind: 'choice',
        title: 'ทำไมไม่แจ้งอัตโนมัติไปเลย?',
        obvious: 'ส่งทุกเคสที่เจอให้ตำรวจทันที',
        trouble: 'โปรแกรมผิดได้ และถ้าแจ้งผิด คนที่เดือดร้อนคือคนที่ไม่ได้ทำอะไร',
        instead: 'ให้โปรแกรมหยุดแค่รวบรวมหลักฐาน คนเป็นคนตัดสินทุกครั้ง'
      },
      {
        kind: 'choice',
        title: 'เริ่มจากการทำผิดแบบไหนก่อน?',
        obvious: 'เริ่มจากแบบที่กล้องจราจรมองหาอยู่แล้ว',
        trouble: 'เท่ากับทำงานซ้ำกับสิ่งที่มีคนทำอยู่',
        instead: 'เลือกสามแบบที่กล้องติดตายตัวแทบจับไม่ได้'
      }
    ],
    takeaway: 'มันหาเคสที่น่าสงสัยและรวบรวมหลักฐานได้แล้ว แต่จะถูกบ่อยแค่ไหนบนถนนกรุงเทพฯ จริงๆ ยังไม่มีใครรู้',
    deeper: {
      lead: 'ครึ่งนี้ตามคลิปหนึ่งคลิปผ่านห้าขั้น อธิบายว่ากฎทั้งสามตัดสินยังไง และโชว์หน้าตรวจ (ส่วนนี้เป็นภาษาอังกฤษ)',
      builtWith: 'Python · YOLO11 · ByteTrack · OpenCV · Flask · pytest',
      terms: [
        {term: 'Proof of concept', plain: 'ตัวแรกที่ทำขึ้นเพื่อดูว่าไอเดียนี้เป็นไปได้ไหม'},
        {term: 'YOLO', plain: 'โมเดล AI สำเร็จรูปที่หารถ คน และสิ่งอื่นๆ ในภาพ'},
        {term: 'Tracking', plain: 'การรู้ว่ารถในภาพนี้คือคันเดียวกับภาพก่อนหน้า'},
        {term: 'Rule', plain: 'คำอธิบายที่เขียนไว้ว่าอะไรถือว่าน่าจะทำผิด'},
        {term: 'Threshold', plain: 'โปรแกรมต้องมั่นใจแค่ไหนถึงจะยกมือบอก'},
        {term: 'PDPA', plain: 'กฎหมายไทยที่คุ้มครองข้อมูลส่วนบุคคล'}
      ]
    },
    nextLead: 'ข้อแรกต้องมาก่อนทุกข้อ ถ้าไม่มีคลิปจริง ที่เหลือก็เป็นการเดา',
    next: [
      {title: 'เก็บคลิปจากถนนกรุงเทพฯ จริง แล้วปรับกฎกับคลิปพวกนั้น', why: 'ที่ผ่านมาปรับค่าด้วยภาพที่คอมพิวเตอร์สร้างกับคลิปจากต่างประเทศเท่านั้น'},
      {title: 'สอนให้หาและอ่านป้ายทะเบียนไทย', why: 'ตอนนี้คนตรวจต้องพิมพ์ทะเบียนเองทุกคัน'},
      {title: 'นับว่าเรื่องที่ตรวจแล้วแจ้งไป มีการดำเนินการกี่เรื่อง', why: 'นี่คือตัวเลขที่โปรเจกต์นี้ทำขึ้นมาเพื่อวัด และตอนนี้ยังไม่มีข้อมูลเลย'},
      {title: 'เพิ่มกฎใหม่ เช่น บรรทุกของไม่คลุมผ้า ท่อเสียงดัง และรถเมล์จอดนอกป้าย', why: 'แต่ละกฎแยกชิ้นกัน พอสามกฎแรกพิสูจน์แล้วก็เพิ่มต่อได้'}
    ]
  }
})

const blobs = [
  {top: '3%', left: '68%', size: 420, color: '#fde68a', speed: -0.45},
  {top: '30%', left: '-12%', size: 380, color: '#c4b5fd', speed: 0.4},
  {top: '58%', left: '72%', size: 360, color: '#fecaca', speed: -0.35},
  {top: '82%', left: '-6%', size: 400, color: '#bfdbfe', speed: 0.3}
]
</script>

<template>
  <div class="rwp relative pt-24 pb-12 lg:pb-24 text-ink">
    <ParallaxBlobs :blobs="blobs"/>
    <SectionProgress/>

    <div class="relative z-10">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <ProjectHero :stats="stats" :title="copy.title" variant="road">
          <p class="text-lg text-ink-2 leading-relaxed mb-4">{{ copy.lead }}</p>
          <p class="text-sm">
            <a :href="sourceUrl" class="rwp-link" rel="noopener noreferrer" target="_blank">{{ copy.source }} →</a>
          </p>
        </ProjectHero>

        <ProjectStory :story="story"/>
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

      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <NextSteps :lead="story.nextLead" :steps="story.next"/>
      </div>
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
</style>
