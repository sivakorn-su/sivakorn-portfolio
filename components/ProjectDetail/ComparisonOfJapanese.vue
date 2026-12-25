<script lang="ts" setup>
import JapaneseScene from '~/components/ProjectDetail/JapaneseScene.vue';
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue';
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue';
import NextSteps from '~/components/ProjectDetail/NextSteps.vue';
import type {ProjectStory as Story} from '~/types/projectStory';
import DtwAlignment from '~/components/ProjectDetail/DtwAlignment.vue';
import WorkflowDiagram from '~/components/ProjectDetail/WorkflowDiagram.vue';
import SpeechPipeline from '~/components/ProjectDetail/SpeechPipeline.vue';
import SimilarityHeatmap from '~/components/ProjectDetail/SimilarityHeatmap.vue';
import IntensityPitch from '~/components/ProjectDetail/IntensityPitch.vue';
import DtwCostSurface from '~/components/ProjectDetail/DtwCostSurface.vue';

const screens = import.meta.glob<string>('~/assets/ui/comparison-of-japanese/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})

/**
 * Every figure in the story is read off the two results tables further down
 * the page. The tables carry no label for which measure is which, so they are
 * called the first and the second. A score of 100% means that the matching word
 * was the closest of all eleven, not that the two voices were the same.
 */

const {tm} = useI18n();

const copy = tm({
  en: {
    title: 'Comparing Japanese pronunciation',
    lead: 'A study that listens to two people say the same Japanese sentence and works out how alike each word sounds, however fast either of them speaks.'
  },
  th: {
    title: 'เปรียบเทียบการออกเสียงภาษาญี่ปุ่น',
    lead: 'งานศึกษาที่ฟังคนสองคนพูดประโยคภาษาญี่ปุ่นประโยคเดียวกัน แล้วบอกว่าแต่ละคำฟังดูเหมือนกันแค่ไหน ไม่ว่าใครจะพูดเร็วหรือช้า'
  }
});

const story = tm<Story>({
  en: {
    analogy: 'Two people hum the same tune, one slowly and one fast. You can still tell it is the same tune. This teaches a computer to do that with spoken words.',
    problem: 'People who learn Japanese on their own can listen to a native speaker, but nobody tells them how close their own version was.',
    does: 'It cuts a recording into words, draws the loudness and the melody of each one, lines the two speakers up, and gives a score for how alike they are.',
    now: 'A finished study on one sentence, read by one man and one woman. Every step runs, from the recording to the score. It has not been tried with learners.',
    facts: [
      {value: '11', label: 'words in the sentence, each compared with all the others'},
      {value: '2', label: 'speakers, one man and one woman'},
      {value: '8 of 11', label: 'words matched best with themselves in the first table'},
      {value: '2 of 11', label: 'did so in the second table'}
    ],
    done: [
      {did: 'Cut each recording into separate words automatically.', got: 'A word is compared with the same word, not with whatever was being said at that second.', tech: 'Vosk, vosk-model-ja-0.22'},
      {did: 'Turned each word into two curves, one for loudness and one for melody.', got: 'Sound becomes something that can be measured and drawn.', tech: 'Praat'},
      {did: 'Lined up the curves by stretching the slower one.', got: 'Speaking fast or slowly does not count against anyone.', tech: 'Dynamic Time Warping, in Python'},
      {did: 'Compared all 11 words from one speaker with all 11 from the other.', got: 'It shows whether a word really is closest to itself, or whether another word looks just as close.'}
    ],
    trials: [
      {
        kind: 'choice',
        title: 'Why not lay one recording over the other?',
        obvious: 'Compare the two recordings second by second.',
        trouble: 'Nobody speaks at the same speed, so after a moment you are comparing different sounds.',
        instead: 'Used a method that stretches and squeezes time until the matching moments meet.'
      },
      {
        kind: 'measured', verdict: 'open',
        title: 'Does a word sound closest to itself?',
        tried: 'Compared the 11 words of one sentence between the two speakers, measured in two ways.',
        result: 'In the first table 8 of 11 words got the top score, and the lowest was 90%. In the second only 2 of 11 did, and the lowest was 54%.',
        so: 'One of the two ways is far steadier than the other. The scores are not ready to be used as a grade.',
        bars: {unit: 'Words with the top score, out of 11', rows: [
          {name: 'First results table', value: 8, shown: '8', best: true},
          {name: 'Second results table', value: 2, shown: '2'}
        ]},
        basis: 'one sentence, 11 words, one man and one woman. The top score means the matching word was the closest of all 11, not that the voices were identical.'
      }
    ],
    takeaway: 'By one of the two measures, most words matched themselves best. By the other, few did. One sentence and two speakers are too few to say how well either would judge a learner.',
    deeper: {
      lead: 'This half shows each step of the study, from the recordings to the results tables, and lets you play with the matching method yourself.',
      builtWith: 'Python · Praat · Vosk · JVS_ver1 recordings',
      terms: [
        {term: 'Pitch', plain: 'How high or low the voice is. It is what gives a sentence its melody.'},
        {term: 'Intensity', plain: 'How loud the voice is at each moment.'},
        {term: 'Dynamic Time Warping (DTW)', plain: 'A way to compare two things that happen at different speeds.'},
        {term: 'Heatmap', plain: 'A table where colour shows the size of each number.'},
        {term: 'Speech recognition', plain: 'Software that listens and works out which words were said, and when.'},
        {term: 'Dataset', plain: 'A prepared collection. Here, recordings of Japanese speakers.'}
      ]
    },
    nextLead: 'The study is finished. If I picked it up again, this is where I would start.',
    next: [
      {title: 'Use more sentences and more speakers', why: 'one sentence from two people cannot show whether the result holds in general.'},
      {title: 'Record learners, and compare the score with a teacher\'s opinion', why: 'the aim is to help people practise, and so far only native speakers have been compared.'},
      {title: 'Compare the shape of the melody, not how high it is', why: 'the woman\'s voice sits higher than the man\'s, so the same melody can look different even when both say it well.'}
    ]
  },
  th: {
    analogy: 'สองคนฮัมเพลงเดียวกัน คนหนึ่งช้า คนหนึ่งเร็ว เราก็ยังฟังออกว่าเป็นเพลงเดียวกัน งานนี้สอนให้คอมพิวเตอร์ทำแบบนั้นได้กับคำพูด',
    problem: 'คนที่เรียนภาษาญี่ปุ่นเองฟังเสียงเจ้าของภาษาได้ แต่ไม่มีใครบอกว่าที่ตัวเองพูดไปใกล้เคียงแค่ไหน',
    does: 'ตัดเสียงออกเป็นคำ วาดเส้นความดังกับเส้นเสียงสูงต่ำของแต่ละคำ จับสองคนมาเทียบกัน แล้วให้คะแนนว่าเหมือนกันแค่ไหน',
    now: 'เป็นงานศึกษาที่จบแล้ว ใช้หนึ่งประโยค อ่านโดยผู้ชายหนึ่งคนและผู้หญิงหนึ่งคน วิธีนี้ทำงานได้ครบตั้งแต่ต้นจนจบ แต่ยังไม่เคยลองกับคนที่กำลังเรียน',
    facts: [
      {value: '11', label: 'คำในประโยค แต่ละคำถูกเทียบกับทุกคำ'},
      {value: '2', label: 'ผู้พูด ชายหนึ่ง หญิงหนึ่ง'},
      {value: '8 จาก 11', label: 'คำที่เหมือนกับตัวมันเองที่สุด ในตารางแรก'},
      {value: '2 จาก 11', label: 'คำที่เป็นแบบนั้นในตารางที่สอง'}
    ],
    done: [
      {did: 'ตัดไฟล์เสียงแต่ละไฟล์ออกเป็นคำโดยอัตโนมัติ', got: 'ได้เทียบคำเดียวกันกับคำเดียวกัน ไม่ใช่เทียบกับอะไรก็ตามที่พูดอยู่ในวินาทีนั้น', tech: 'Vosk, vosk-model-ja-0.22'},
      {did: 'แปลงแต่ละคำเป็นสองเส้น คือความดังกับเสียงสูงต่ำ', got: 'เสียงกลายเป็นสิ่งที่วัดได้และวาดออกมาดูได้', tech: 'Praat'},
      {did: 'จับสองเส้นมาวางให้ตรงกัน โดยยืดเส้นที่ช้ากว่า', got: 'พูดเร็วหรือช้าก็ไม่ทำให้เสียคะแนน', tech: 'Dynamic Time Warping เขียนด้วย Python'},
      {did: 'เทียบทั้ง 11 คำของคนหนึ่งกับทั้ง 11 คำของอีกคน', got: 'เห็นว่าคำหนึ่งเหมือนตัวมันเองที่สุดจริงไหม หรือมีคำอื่นที่ดูใกล้พอกัน'}
    ],
    trials: [
      {
        kind: 'choice',
        title: 'ทำไมไม่เอาเสียงสองไฟล์มาวางทับกันเลย?',
        obvious: 'เทียบสองไฟล์กันวินาทีต่อวินาที',
        trouble: 'ไม่มีใครพูดเร็วเท่ากัน ผ่านไปแป๊บเดียวก็กลายเป็นเทียบคนละเสียงแล้ว',
        instead: 'ใช้วิธีที่ยืดและหดเวลา จนจังหวะที่ตรงกันมาเจอกัน'
      },
      {
        kind: 'measured', verdict: 'open',
        title: 'คำเดียวกันฟังดูเหมือนกันที่สุดจริงไหม?',
        tried: 'เทียบ 11 คำในหนึ่งประโยคระหว่างผู้พูดสองคน โดยวัดสองแบบ',
        result: 'ตารางแรก 8 จาก 11 คำได้คะแนนสูงสุด ต่ำสุดคือ 90% ส่วนตารางที่สองได้แค่ 2 จาก 11 คำ และต่ำสุดเหลือ 54%',
        so: 'วิธีวัดแบบหนึ่งนิ่งกว่าอีกแบบมาก คะแนนนี้จึงยังไม่พร้อมเอาไปใช้ให้เกรดใคร',
        bars: {unit: 'จำนวนคำที่ได้คะแนนสูงสุด จาก 11 คำ', rows: [
          {name: 'ตารางผลลัพธ์แรก', value: 8, shown: '8', best: true},
          {name: 'ตารางผลลัพธ์ที่สอง', value: 2, shown: '2'}
        ]},
        basis: 'หนึ่งประโยค 11 คำ ชายหนึ่งคน หญิงหนึ่งคน คะแนนสูงสุดแปลว่าคำที่ตรงกันอยู่ใกล้ที่สุดใน 11 คำ ไม่ได้แปลว่าเสียงเหมือนกันเป๊ะ'
      }
    ],
    takeaway: 'วัดแบบหนึ่ง คำส่วนใหญ่เหมือนตัวมันเองที่สุด แต่วัดอีกแบบมีแค่ไม่กี่คำ หนึ่งประโยคกับสองคนยังน้อยเกินไปที่จะบอกว่าแบบไหนตัดสินคนเรียนได้ดี',
    deeper: {
      lead: 'ครึ่งนี้เล่าแต่ละขั้นของงาน ตั้งแต่ไฟล์เสียงจนถึงตารางผลลัพธ์ และให้ลองเล่นวิธีจับคู่ได้เอง (ส่วนนี้เป็นภาษาอังกฤษ)',
      builtWith: 'Python · Praat · Vosk · ไฟล์เสียง JVS_ver1',
      terms: [
        {term: 'Pitch', plain: 'เสียงสูงหรือต่ำ เป็นสิ่งที่ทำให้ประโยคมีทำนอง'},
        {term: 'Intensity', plain: 'ความดังของเสียงในแต่ละจังหวะ'},
        {term: 'Dynamic Time Warping (DTW)', plain: 'วิธีเทียบสองสิ่งที่เกิดขึ้นด้วยความเร็วไม่เท่ากัน'},
        {term: 'Heatmap', plain: 'ตารางที่ใช้สีบอกว่าตัวเลขมากหรือน้อย'},
        {term: 'Speech recognition', plain: 'โปรแกรมที่ฟังแล้วบอกว่าพูดคำไหน ตอนไหน'},
        {term: 'Dataset', plain: 'ชุดข้อมูลที่เตรียมไว้แล้ว ในที่นี้คือไฟล์เสียงคนพูดภาษาญี่ปุ่น'}
      ]
    },
    nextLead: 'งานนี้จบไปแล้ว แต่ถ้าได้กลับมาทำต่อ ผมจะเริ่มจากตรงนี้',
    next: [
      {title: 'ใช้ประโยคและคนพูดให้มากขึ้น', why: 'ประโยคเดียวจากสองคนบอกไม่ได้ว่าผลนี้ใช้ได้ทั่วไปไหม'},
      {title: 'อัดเสียงคนที่กำลังเรียน แล้วเทียบคะแนนกับความเห็นของครู', why: 'เป้าหมายคือช่วยคนฝึกพูด แต่ที่ผ่านมาเทียบแค่เจ้าของภาษาด้วยกัน'},
      {title: 'เทียบรูปทรงของทำนองเสียง แทนที่จะเทียบว่าสูงแค่ไหน', why: 'เสียงผู้หญิงสูงกว่าเสียงผู้ชาย ทำนองเดียวกันเลยดูต่างกันได้ แม้ทั้งคู่พูดถูก'}
    ]
  }
});
</script>

<template>
  <ReadingProgress/>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto pt-24 pb-12 lg:pb-24">
    <img v-reveal:wipe="{ duration: 1.1 }" alt="Japanese DTW Project Header" class="on-paper w-full mb-10 rounded-lg shadow-lg" src="/my-project/dtw.png">

    <div>
      <h1 v-reveal="{ y: 26 }" class="text-3xl font-bold text-accent mb-4 flex items-center">
        <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🎌</span>
        <span>{{ copy.title }}</span>
      </h1>
      <p v-reveal="{ y: 22 }" class="text-lg text-ink-2 leading-relaxed">{{ copy.lead }}</p>

      <ProjectStory :story="story">
        <JapaneseScene/>
        <SystemScreens :files="screens" slug="comparison-of-japanese"/>
      </ProjectStory>

      <!-- Workflow Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">⏱️</span>
          <span>Workflow</span>
        </h2>
        <ClientOnly>
          <WorkflowDiagram/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original diagram</summary>
          <img alt="Project Workflow Diagram" class="on-paper w-full rounded-lg shadow-md mt-3" src="/my-project/workflow.png">
        </details>
      </section>

      <!-- Speech Analysis Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🔍</span>
          <span>Speech Analysis</span>
        </h2>
        <ClientOnly>
          <SpeechPipeline/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original Praat capture</summary>
          <img alt="Speech Data Transformation" class="on-paper w-full rounded-lg shadow-md mt-3"
               src="/my-project/transform-data.png">
        </details>
      </section>

      <!-- Dataset Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">💾</span>
          <span>Dataset: JVS_ver1</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="JVS Dataset Overview" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/dataset.png">
      </section>

      <!-- Voice Recognition Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🗣️</span>
          <span>Speech Recognition</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="Vosk Model Speech Recognition" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/DataPrediction.png">
        <p class="text-ink-2">
          Using vosk-model-ja-0.22, a specialized toolkit for Japanese speech recognition and analysis.
        </p>
      </section>

      <!-- Data Transformation Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">📈</span>
          <span>Intensity & Pitch Conversion</span>
        </h2>
        <ClientOnly>
          <IntensityPitch/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original figures 2–4</summary>
          <img alt="Audio to Intensity and Pitch Transformation" class="on-paper w-full rounded-lg shadow-md mt-3"
               src="/my-project/ConvertToIntensityAndPitch.png">
        </details>
      </section>

      <!-- Speaker Comparison Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🔊</span>
          <span>Speaker Comparison</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="Male and Female Speaker Comparison" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/compear.png">
        <p class="text-ink-2">
          Visual representation of speech patterns between male and female speakers.
        </p>
      </section>

      <!-- DTW Explanation Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🔄</span>
          <span>Dynamic Time Warping</span>
        </h2>
        <p class="text-ink-2 leading-relaxed mb-6">
          Dynamic Time Warping measures similarity between time-dependent sequences. It finds the optimal alignment
          between two series by stretching or compressing segments to absorb differences in speed, which is what makes
          it usable for comparing speech regardless of how fast someone talks.
        </p>

        <!-- runs the real algorithm in the browser, client-only for three.js/WebGL -->
        <ClientOnly>
          <DtwAlignment/>
          <template #fallback>
            <div class="dtw-placeholder">Loading the interactive alignment…</div>
          </template>
        </ClientOnly>

        <ClientOnly>
          <DtwCostSurface class="mt-6"/>
        </ClientOnly>

        <p class="text-sm text-ink-dim mt-4">
          Both visualisations run the same DTW implementation used in the project, over synthetic pitch contours so the
          page stays interactive. The study itself ran it against Praat pitch tracks extracted from JVS_ver1.
        </p>
      </section>

      <!-- Heatmap Comparison Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🌡️</span>
          <span>Speaker Similarity Heatmap</span>
        </h2>
        <ClientOnly>
          <SimilarityHeatmap/>
        </ClientOnly>
        <details class="original-figure">
          <summary>Original heatmaps from the study</summary>
          <img alt="Speaker Comparison Heatmap" class="on-paper w-full rounded-lg shadow-md mt-3" src="/my-project/heatmap.png">
        </details>
      </section>

      <!-- Results Section -->
      <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8 shadow-md hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold mb-6 flex items-center">
          <span aria-hidden="true" class="heading-emoji flex items-center justify-center">🏁</span>
          <span>Comparison Results</span>
        </h2>
        <img v-reveal:wipe="{ duration: 1.1 }" alt="Final Comparison Results" class="on-paper w-full rounded-lg shadow-md mb-6"
             src="/my-project/Result.png">
        <p class="text-ink-2 leading-relaxed">
          Each percentage says how close the matching word came to being the closest of all 11. A score of 100% means
          that it was the closest, not that the two voices were identical.
        </p>
      </section>

      <NextSteps :lead="story.nextLead" :steps="story.next"/>
    </div>
  </div>
</template>

<style scoped>
.heading-emoji {
  display: inline-flex;
  margin-right: 0.75rem;
  font-size: 1.25em;
  width: 1.5em;
  height: 1.5em;
}

h1, h2, h3 {
  letter-spacing: 0.05em;
}

.original-figure {
  margin-top: 1rem;
  font-size: 0.85rem;
}

.original-figure summary {
  cursor: pointer;
  color: var(--ink-dim);
  width: fit-content;
}

.original-figure summary:hover {
  color: var(--chart-6);
}

.dtw-placeholder {
  display: grid;
  place-items: center;
  min-height: 320px;
  border-radius: 0.75rem;
  border: 1px solid var(--border);
  background: var(--surface-sunken);
  color: var(--ink-dim);
  font-size: 0.9rem;
}

.bg-surface {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.bg-surface:hover {
  transform: translateY(-2px);
}
</style>
