<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import TranscriptionScene from '~/components/ProjectDetail/TranscriptionScene.vue'
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue'
import OverlapBranch from '~/components/ProjectDetail/OverlapBranch.vue'
import ModelStack from '~/components/ProjectDetail/ModelStack.vue'
import TranscriptLine from '~/components/ProjectDetail/TranscriptLine.vue'
import EngineeringCalls from '~/components/ProjectDetail/EngineeringCalls.vue'

/**
 * Written from the Space's own source rather than from memory: README.md,
 * config.py and models.py in sivakorn-su/project-voice-diarzation. The GitHub
 * mirror is not publicly readable, so nothing here comes from it.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    sections: {
      system: 'The system', pipeline: 'From recording to transcript', overlap: 'Talking over each other',
      running: 'What is running', output: 'What comes back', calls: 'The calls I made', built: 'What I built'
    },
    stack: 'FastAPI · pyannote · faster-whisper · Asteroid · WeSpeaker · DeepSeek-V3 · Docker',
    heroTitle: 'Meeting Transcription & Speaker Diarization',
    heroLead: 'A meeting recording goes in; a transcript comes back with every line attributed to a speaker, timed, scored for confidence, and readable in Thai. The work is not the transcription — a model does that. The work is everything around it: deciding who was speaking, handling the moments when that question has two answers at once, and keeping the timing honest while the text is cleaned up.',
    heroNote: 'Runs as a FastAPI service in a Docker container on Hugging Face Spaces, with a browser UI, a health endpoint, and generated API docs. Nineteen languages, auto-detection included.',
    pipelineTitle: 'From recording to transcript',
    pipelineLead: 'Six stops, in order. Only one of them is the transcription step — the rest are what make its output usable.',
    pipelineHint: 'Scroll, and follow the recording',
    pipeline: [
      {icon: 'chat', tag: 'Upload', title: 'A recording arrives', body: 'Audio or video, up to a gigabyte by default, resampled to 16 kHz mono and normalised before anything else looks at it.'},
      {icon: 'search', tag: 'pyannote', title: 'Who spoke, and when', body: 'pyannote/speaker-diarization-3.1 marks the turns. A second pipeline, overlapped-speech-detection, marks the stretches where two people are talking at once — a separate question, asked separately.'},
      {icon: 'braces', tag: 'Branching', title: 'The timeline splits in two', body: 'Clean turns and overlapping ones stop being the same problem here, and take different routes through the rest of the system.'},
      {icon: 'vector', tag: 'Whisper', title: 'Speech becomes text', body: 'faster-whisper 1.1.1 runs large-v3 in float16, walking down a seven-model fallback chain when a machine cannot hold it. A Together-hosted whisper-large-v3 can serve instead, off by default so nobody spends money by accident.'},
      {icon: 'prompt', tag: 'Stitching', title: 'Put back in order', body: 'Both routes rejoin on one timeline, each line carrying its speaker, its span, its confidence, and whether it came from an overlap.'},
      {icon: 'chip', tag: 'LLM', title: 'Thai is tidied last', body: 'PyThaiNLP handles tokenisation, then DeepSeek-V3 picks the clearest of several candidate transcriptions and fixes only the misspellings — after the timing is settled, so nothing shifts under the timestamps.'}
    ],
    overlapTitle: 'When two people talk at once',
    overlapLead: 'This is the part that made the project worth building. In a real meeting people interrupt each other, and a single waveform then holds two voices with one speaker label attached to it.',
    runningTitle: 'What is actually running',
    runningLead: '"Uses Whisper" is not a description anyone can check. This is every model and library the container loads, in the order the audio meets them, read off the Space\'s own requirements and loader.',
    outputTitle: 'What comes back',
    outputLead: 'Every line carries enough context to be checked rather than trusted, and the run reports on itself.',
    callsTitle: 'The work is not the model',
    callsLead: 'Nothing here was trained. Every model in this system was already finished and published by someone else, and downloading them is the easy part — a few lines each. The work is what you do with what they hand back, and in each of these four the first instinct is the wrong one.',
    builtTitle: 'What I built',
    builtA: 'The pipeline',
    builtAItems: [
      'Built the whole six-stage path as an asynchronous FastAPI service, from upload through to export.',
      'Split the timeline on overlap detection and gave each kind of segment its own route, with source separation and voice matching on the harder one.',
      'Put Thai correction after stitching rather than before, so cleaning the text cannot disturb the timings it is attached to.'
    ],
    builtB: 'Making it run anywhere',
    builtBItems: [
      'Gave the transcriber a fallback chain, so a machine that cannot hold large-v3 still serves rather than failing to start.',
      'Made the backend swappable between a local Whisper and a hosted one, with the local default chosen so nobody spends money by accident.',
      'Containerised it for a read-only Space filesystem: caches redirected, thread counts pinned, and an upload ceiling that is configurable rather than assumed.'
    ],
    liveOn: 'Live on Hugging Face Spaces as',
    licence: 'Apache-2.0.'
  },
  th: {
    sections: {
      system: 'ตัวระบบ', pipeline: 'จากไฟล์เสียงสู่ transcript', overlap: 'เวลาพูดทับกัน',
      running: 'อะไรรันอยู่บ้าง', output: 'ได้อะไรกลับมา', calls: 'การตัดสินใจที่ผมทำ', built: 'ผมทำอะไรบ้าง'
    },
    stack: 'FastAPI · pyannote · faster-whisper · Asteroid · WeSpeaker · DeepSeek-V3 · Docker',
    heroTitle: 'ถอดเสียงประชุมและแยกผู้พูด',
    heroLead: 'โยนไฟล์อัดประชุมเข้าไป ได้ transcript กลับมาโดยทุกบรรทัดระบุว่าใครพูด มีเวลากำกับ มีคะแนนความชัด และอ่านภาษาไทยรู้เรื่อง งานจริงไม่ใช่การถอดเสียง — โมเดลทำให้อยู่แล้ว งานจริงคือทุกอย่างที่อยู่รอบมัน: ตัดสินว่าใครกำลังพูด รับมือกับจังหวะที่คำถามนั้นมีสองคำตอบพร้อมกัน และรักษาเวลาให้ตรงระหว่างที่เก็บกวาดข้อความ',
    heroNote: 'รันเป็น FastAPI service ใน Docker container บน Hugging Face Spaces มีหน้าเว็บ มี health endpoint และ API docs ที่สร้างอัตโนมัติ รองรับสิบเก้าภาษา รวมการตรวจภาษาอัตโนมัติ',
    pipelineTitle: 'จากไฟล์อัดสู่ transcript',
    pipelineLead: 'หกจุด เรียงตามลำดับ มีแค่จุดเดียวที่เป็นการถอดเสียง ที่เหลือคือสิ่งที่ทำให้ผลของมันใช้งานได้จริง',
    pipelineHint: 'เลื่อนลง แล้วตามไฟล์เสียงไป',
    pipeline: [
      {icon: 'chat', tag: 'Upload', title: 'ไฟล์อัดเข้ามา', body: 'เสียงหรือวิดีโอ ค่าเริ่มต้นไม่เกินหนึ่งกิกะไบต์ แปลงเป็น 16 kHz mono แล้ว normalise ก่อนที่อย่างอื่นจะได้ดู'},
      {icon: 'search', tag: 'pyannote', title: 'ใครพูด และพูดตอนไหน', body: 'pyannote/speaker-diarization-3.1 ขีดช่วงที่แต่ละคนพูด แล้วอีก pipeline หนึ่งคือ overlapped-speech-detection ขีดช่วงที่มีสองคนพูดพร้อมกัน — เป็นคนละคำถาม และถามแยกกัน'},
      {icon: 'braces', tag: 'Branching', title: 'เส้นเวลาผ่าออกเป็นสอง', body: 'ช่วงที่เสียงชัดกับช่วงที่เสียงซ้อนเลิกเป็นปัญหาเดียวกันตรงนี้ แล้วแยกเส้นทางกันไปในระบบที่เหลือ'},
      {icon: 'vector', tag: 'Whisper', title: 'เสียงกลายเป็นข้อความ', body: 'faster-whisper 1.1.1 รัน large-v3 แบบ float16 และไล่ลงบันไดสำรองเจ็ดตัวเมื่อเครื่องรับไม่ไหว จะสลับไปใช้ whisper-large-v3 ที่ Together โฮสต์ก็ได้ ปิดไว้เป็นค่าเริ่มต้นจะได้ไม่มีใครเผลอเสียเงิน'},
      {icon: 'prompt', tag: 'Stitching', title: 'เรียงกลับเข้าที่', body: 'สองเส้นทางมาบรรจบบนเส้นเวลาเดียว แต่ละบรรทัดพก speaker ช่วงเวลา คะแนนความชัด และบอกว่ามาจากช่วงเสียงซ้อนหรือเปล่า'},
      {icon: 'chip', tag: 'LLM', title: 'ภาษาไทยถูกเก็บกวาดท้ายสุด', body: 'PyThaiNLP ตัดคำ แล้ว DeepSeek-V3 เลือกคำอ่านที่ชัดที่สุดจากหลายตัวเลือกและแก้เฉพาะคำสะกดผิด — หลังเวลานิ่งแล้ว จะได้ไม่มีอะไรเลื่อนใต้ timestamp'}
    ],
    overlapTitle: 'เวลาสองคนพูดพร้อมกัน',
    overlapLead: 'นี่คือส่วนที่ทำให้โปรเจกต์นี้คุ้มจะสร้าง ในประชุมจริงคนพูดแทรกกันตลอด แล้วคลื่นเสียงเส้นเดียวก็ถือสองเสียงไว้ โดยมีป้ายชื่อคนพูดติดอยู่แค่ป้ายเดียว',
    runningTitle: 'จริงๆ แล้วอะไรรันอยู่',
    runningLead: '"ใช้ Whisper" ไม่ใช่คำอธิบายที่ใครตรวจสอบได้ นี่คือทุกโมเดลและทุก library ที่ container โหลด เรียงตามลำดับที่เสียงเดินผ่าน อ่านจาก requirements และตัวโหลดของ Space เอง',
    outputTitle: 'ได้อะไรกลับมา',
    outputLead: 'ทุกบรรทัดพกบริบทมากพอที่จะถูกตรวจสอบ ไม่ใช่แค่ให้เชื่อ และตัวรันก็รายงานตัวเอง',
    callsTitle: 'งานจริงไม่ใช่ตัวโมเดล',
    callsLead: 'ในนี้ไม่มีอะไรถูกเทรนเลย ทุกโมเดลในระบบนี้คนอื่นทำเสร็จและเผยแพร่ไว้แล้ว การโหลดมาใช้เป็นส่วนที่ง่ายที่สุด — อย่างละไม่กี่บรรทัด งานจริงคือสิ่งที่คุณทำกับสิ่งที่มันคืนกลับมา และทั้งสี่ข้อนี้สัญชาตญาณแรกผิดทุกข้อ',
    builtTitle: 'ผมทำอะไรบ้าง',
    builtA: 'ตัว pipeline',
    builtAItems: [
      'สร้างเส้นทางหกขั้นทั้งหมดเป็น FastAPI service แบบ asynchronous ตั้งแต่อัปโหลดจนถึง export',
      'ผ่าเส้นเวลาด้วยการตรวจเสียงซ้อน แล้วให้ segment แต่ละแบบมีเส้นทางของตัวเอง โดยฝั่งที่ยากกว่ามีการแยกเสียงและจับคู่เสียงกับเจ้าของ',
      'วางการแก้ภาษาไทยไว้หลังการเย็บเส้นเวลาแทนที่จะไว้ก่อน การเก็บกวาดข้อความจึงรบกวนเวลาที่ผูกอยู่กับมันไม่ได้'
    ],
    builtB: 'ทำให้รันที่ไหนก็ได้',
    builtBItems: [
      'ให้ตัวถอดเสียงมีบันไดสำรอง เครื่องที่ใส่ large-v3 ไม่ไหวก็ยังเสิร์ฟได้แทนที่จะสตาร์ทไม่ขึ้น',
      'ทำให้สลับ backend ระหว่าง Whisper ที่รันเองกับตัวที่ hosted ได้ และเลือกให้รันเองเป็นค่าเริ่มต้น จะได้ไม่มีใครเผลอเสียเงิน',
      'ทำ container ให้อยู่กับ filesystem ของ Space ที่เขียนไม่ได้: เปลี่ยนทาง cache, pin จำนวน thread และทำเพดานอัปโหลดให้ตั้งค่าได้แทนที่จะสมมติเอา'
    ],
    liveOn: 'ใช้งานจริงบน Hugging Face Spaces ที่',
    licence: 'สัญญาอนุญาต Apache-2.0'
  }
})

const screens = import.meta.glob<string>('~/assets/ui/meeting-transcription/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>

<template>
  <div class="py-12 lg:py-24 text-ink">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" :data-flow-section="copy.sections.system">
      <section v-reveal="{ y: 40 }" class="bg-surface rounded-lg border border-line-soft p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-accent mb-3">
          {{ copy.stack }}
        </p>
        <h1 class="text-3xl md:text-4xl font-bold text-ink mb-6">
          {{ copy.heroTitle }}
        </h1>
        <p class="text-ink-2 leading-relaxed mb-4">
          {{ copy.heroLead }}
        </p>
        <p class="text-ink-muted text-sm leading-relaxed">
          {{ copy.heroNote }}
        </p>
      </section>

      <TranscriptionScene class="mt-6"/>
      <SystemScreens class="mt-8" :files="screens" slug="meeting-transcription"/>
    </div>

    <section class="mt-14" :data-flow-section="copy.sections.pipeline">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          {{ copy.pipelineTitle }}
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          {{ copy.pipelineLead }}
        </p>
      </div>
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <JourneyPath :pace="56" :stops="copy.pipeline" :hint="copy.pipelineHint"/>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.overlap">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.overlapTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.overlapLead }}
      </p>
      <OverlapBranch/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.running">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.runningTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.runningLead }}
      </p>
      <ModelStack/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.output">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.outputTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.outputLead }}
      </p>

      <TranscriptLine/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.calls">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.callsTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.callsLead }}
      </p>
      <EngineeringCalls/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.built">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
        {{ copy.builtTitle }}
      </h2>

      <div v-reveal:stagger="{ each: 0.14, y: 32 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-surface-sunken p-6">
          <h3 class="text-xl font-semibold mb-4">{{ copy.builtA }}</h3>
          <ul class="space-y-3 text-ink-2 leading-relaxed">
            <li v-for="item in copy.builtAItems" :key="item">{{ item }}</li>
          </ul>
        </article>

        <article class="rounded-lg bg-surface-sunken p-6">
          <h3 class="text-xl font-semibold mb-4">{{ copy.builtB }}</h3>
          <ul class="space-y-3 text-ink-2 leading-relaxed">
            <li v-for="item in copy.builtBItems" :key="item">{{ item }}</li>
          </ul>
        </article>
      </div>

      <p v-reveal="{ y: 20 }" class="text-sm text-ink-dim mt-8">
        {{ copy.liveOn }}
        <a class="text-accent hover:underline"
           href="https://huggingface.co/spaces/sivakorn-su/project-voice-diarzation"
           rel="noopener noreferrer" target="_blank">sivakorn-su/project-voice-diarzation</a>. {{ copy.licence }}
      </p>
    </section>
  </div>
</template>
