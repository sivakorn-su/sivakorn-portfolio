<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import TranscriptionScene from '~/components/ProjectDetail/TranscriptionScene.vue'
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue'
import OverlapBranch from '~/components/ProjectDetail/OverlapBranch.vue'
import ModelStack from '~/components/ProjectDetail/ModelStack.vue'
import TranscriptLine from '~/components/ProjectDetail/TranscriptLine.vue'
import EngineeringCalls from '~/components/ProjectDetail/EngineeringCalls.vue'
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue'
import NextSteps from '~/components/ProjectDetail/NextSteps.vue'
import type {ProjectStory as Story} from '~/types/projectStory'

/**
 * Written from the Space's own source rather than from memory: README.md,
 * config.py and models.py in sivakorn-su/project-voice-diarzation. One thing in
 * the story comes from that repository's history instead: the overlap route that
 * never ran until June 2026. The Space is private and paused, so the page names
 * it without linking to it.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    sections: {
      pipeline: 'From recording to transcript', overlap: 'Talking over each other',
      running: 'What is running', output: 'What comes back', calls: 'The calls I made'
    },
    heroTitle: 'Meeting Transcription & Speaker Diarization',
    heroLead: 'Upload a meeting recording and get back a written record of who said what, and when. It is made for Thai meetings, including the moments when people talk over each other.',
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
    hosted: 'Packaged as a Docker container for Hugging Face Spaces, under Apache-2.0. The hosted copy is private and switched off at the moment.'
  },
  th: {
    sections: {
      pipeline: 'จากไฟล์เสียงสู่ transcript', overlap: 'เวลาพูดทับกัน',
      running: 'อะไรรันอยู่บ้าง', output: 'ได้อะไรกลับมา', calls: 'การตัดสินใจที่ผมทำ'
    },
    heroTitle: 'ถอดเสียงประชุมและแยกผู้พูด',
    heroLead: 'อัปโหลดไฟล์อัดประชุม แล้วได้บันทึกว่าใครพูดอะไร ตอนไหน ทำมาเพื่อประชุมภาษาไทย รวมถึงช่วงที่คนพูดแทรกกัน',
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
    hosted: 'แพ็กเป็น Docker container สำหรับ Hugging Face Spaces สัญญาอนุญาต Apache-2.0 ตอนนี้ตัวที่โฮสต์ไว้เป็นแบบส่วนตัวและปิดอยู่'
  }
})

const story = tm<Story>({
  en: {
    analogy: 'It is a patient secretary with a recorder. They write down who said what, and when two people spoke at once, they play it again and listen to one voice at a time.',
    problem: 'Typing up a meeting by hand is slow. Ordinary speech-to-text gives you one long block with no names, and it stumbles when two people speak at once.',
    does: 'It works out who is speaking and when, turns speech into text, separates voices that overlap, and corrects Thai spelling at the end.',
    now: 'The whole path works, from upload to download. Its accuracy has not been measured yet, so there is no score to show, and the hosted copy is switched off at the moment.',
    facts: [
      {value: '6', label: 'steps from recording to transcript'},
      {value: '18', label: 'languages, plus automatic detection'},
      {value: '4', label: 'download formats, including two for subtitles'},
      {value: '1 GB', label: 'largest file it accepts by default'}
    ],
    done: [
      {did: 'Built the whole path from upload to download as one service.', got: 'One upload gives a transcript where every line has a speaker label, a time, and a score for how clear the sound was.', tech: 'FastAPI · Docker'},
      {did: 'Gave the moments when people talk over each other their own route.', got: 'The two voices are pulled apart first, so each person gets their own line instead of one garbled line.', tech: 'pyannote · Asteroid ConvTasNet · WeSpeaker'},
      {did: 'Corrected the Thai spelling last, after the times were settled.', got: 'Subtitles stay in step with the voices.', tech: 'PyThaiNLP · DeepSeek-V3'},
      {did: 'Gave it smaller speech models to fall back on.', got: 'A computer that cannot hold the biggest one still works, instead of refusing to start.', tech: 'faster-whisper'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'used', chip: 'No, now fixed',
        title: 'Did the route for overlapping voices work at first?',
        tried: 'Gave the moments when voices overlap a route of their own.',
        result: 'It never ran. Its model loaded, but the code that needed it was still looking at an empty value, so every overlap was treated as normal speech.',
        so: 'Fixed in June 2026. Overlapping speech now takes its own route.',
        basisLabel: 'How I know:',
        basis: 'the change to the code that fixed it. It is not a score, and how much the transcripts improved has not been measured.'
      },
      {
        kind: 'choice',
        title: 'Should an AI polish the Thai?',
        obvious: 'Hand over the sentence and ask for a better one.',
        trouble: 'It may rewrite, translate or explain. Then it is no longer a record of what was said.',
        instead: 'Gave it several versions of the same moment, asked it to pick the clearest, and allowed it to fix spelling only.'
      },
      {
        kind: 'choice',
        title: 'What about very short sounds?',
        obvious: 'Delete them as noise.',
        trouble: 'Nobody would know that something was removed, or why.',
        instead: 'Kept everything and marked it with a reason, so the reader decides.'
      }
    ],
    takeaway: 'The speech model is the easy part. What makes the result usable is knowing who spoke, handling interruptions, and checking that each step really runs.',
    deeper: {
      lead: 'This half follows a recording through all six steps, lists every model involved, and explains four decisions where the first instinct was wrong.',
      builtWith: 'FastAPI · pyannote · faster-whisper · Asteroid · WeSpeaker · DeepSeek-V3 · Docker',
      terms: [
        {term: 'Diarization', plain: 'Working out who is speaking, and when.'},
        {term: 'Overlap', plain: 'A moment when two people speak at the same time.'},
        {term: 'Whisper', plain: 'A ready-made AI model that turns speech into text.'},
        {term: 'Segment', plain: 'A short stretch of the recording with a start and an end.'},
        {term: 'Confidence score', plain: 'Here, how clear the sound was. It does not say whether the words are right.'},
        {term: 'LLM', plain: 'An AI that works with text, used here only to correct spelling.'}
      ]
    },
    nextLead: 'The first one matters most, because everything after it depends on having a score.',
    next: [
      {title: 'Measure it on real Thai meetings', why: 'nobody knows yet how many words, or how many speaker labels, it gets wrong.'},
      {title: 'Compare the results with and without the overlap route', why: 'the route now runs, but how much it helps has not been measured.'},
      {title: 'Check the clarity score against real mistakes', why: 'it only says how easy the sound was to hear. It would be far more useful if a low score really pointed at wrong words.'},
      {title: 'Open a demo that anyone can try', why: 'the hosted copy is switched off, so a visitor has to take this page\'s word for it.'}
    ]
  },
  th: {
    analogy: 'เหมือนเลขาที่ใจเย็นและมีเครื่องอัด จดว่าใครพูดอะไร พอถึงช่วงที่สองคนพูดพร้อมกัน ก็ย้อนฟังใหม่ทีละเสียง',
    problem: 'นั่งพิมพ์บันทึกประชุมเองช้ามาก ส่วนโปรแกรมถอดเสียงทั่วไปให้ข้อความก้อนเดียวยาวๆ ไม่มีชื่อคนพูด และรวนทันทีที่สองคนพูดพร้อมกัน',
    does: 'หาว่าใครพูดตอนไหน แปลงเสียงเป็นข้อความ แยกเสียงที่ทับกันออกจากกัน แล้วแก้คำสะกดภาษาไทยเป็นขั้นสุดท้าย',
    now: 'ใช้งานได้ครบตั้งแต่อัปโหลดจนถึงดาวน์โหลด แต่ยังไม่ได้วัดความแม่น จึงยังไม่มีคะแนนให้โชว์ และตัวที่โฮสต์ไว้ปิดอยู่ตอนนี้',
    facts: [
      {value: '6', label: 'ขั้นตอน จากไฟล์เสียงถึงบันทึกประชุม'},
      {value: '18', label: 'ภาษา และตรวจภาษาให้อัตโนมัติ'},
      {value: '4', label: 'รูปแบบไฟล์ให้ดาวน์โหลด สองแบบเป็น subtitle'},
      {value: '1 GB', label: 'ขนาดไฟล์สูงสุดที่รับเป็นค่าเริ่มต้น'}
    ],
    done: [
      {did: 'สร้างเส้นทางทั้งหมดตั้งแต่อัปโหลดถึงดาวน์โหลดเป็นบริการเดียว', got: 'อัปโหลดครั้งเดียวได้บันทึกที่ทุกบรรทัดมีป้ายคนพูด เวลา และคะแนนว่าเสียงชัดแค่ไหน', tech: 'FastAPI · Docker'},
      {did: 'ให้ช่วงที่คนพูดแทรกกันมีเส้นทางของตัวเอง', got: 'แยกสองเสียงออกจากกันก่อน แต่ละคนจึงได้บรรทัดของตัวเอง ไม่ใช่บรรทัดเดียวที่มั่วๆ', tech: 'pyannote · Asteroid ConvTasNet · WeSpeaker'},
      {did: 'แก้คำสะกดไทยเป็นขั้นสุดท้าย หลังเวลาทุกบรรทัดนิ่งแล้ว', got: 'subtitle ยังตรงกับเสียงพูด', tech: 'PyThaiNLP · DeepSeek-V3'},
      {did: 'เตรียมโมเดลถอดเสียงตัวเล็กกว่าไว้สำรอง', got: 'เครื่องที่รับตัวใหญ่สุดไม่ไหวก็ยังทำงานได้ ไม่ใช่เปิดไม่ขึ้น', tech: 'faster-whisper'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'used', chip: 'ไม่ แต่แก้แล้ว',
        title: 'เส้นทางแยกเสียงซ้อน ใช้ได้ตั้งแต่แรกไหม?',
        tried: 'ให้ช่วงที่เสียงซ้อนกันมีเส้นทางของตัวเอง',
        result: 'มันไม่เคยทำงานเลย ตัวโมเดลโหลดขึ้นมาแล้ว แต่โค้ดที่ต้องใช้ยังมองเห็นเป็นค่าว่าง ทุกช่วงที่เสียงซ้อนจึงถูกทำเหมือนเสียงพูดปกติ',
        so: 'แก้แล้วเมื่อมิถุนายน 2569 ตอนนี้ช่วงเสียงซ้อนไปตามเส้นทางของมันจริง',
        basisLabel: 'รู้ได้จาก',
        basis: 'โค้ดที่แก้บั๊กนี้ ไม่ใช่คะแนน และยังไม่ได้วัดว่าบันทึกประชุมดีขึ้นแค่ไหน'
      },
      {
        kind: 'choice',
        title: 'ให้ AI ช่วยเกลาภาษาไทยดีไหม?',
        obvious: 'ส่งประโยคไป แล้วขอให้เขียนให้ดีขึ้น',
        trouble: 'มันอาจเขียนใหม่ แปล หรืออธิบายเพิ่ม แล้วก็ไม่ใช่บันทึกของสิ่งที่พูดจริงอีกต่อไป',
        instead: 'ส่งคำอ่านหลายแบบของช่วงเดียวกันไป ให้เลือกแบบที่ชัดที่สุด และแก้ได้แค่คำสะกด'
      },
      {
        kind: 'choice',
        title: 'เสียงสั้นๆ แวบเดียว ทำยังไงดี?',
        obvious: 'ลบทิ้งเพราะเป็นเสียงรบกวน',
        trouble: 'จะไม่มีใครรู้เลยว่ามีอะไรถูกลบ หรือลบเพราะอะไร',
        instead: 'เก็บไว้ทั้งหมดแล้วติดป้ายพร้อมเหตุผล ให้คนอ่านเป็นคนตัดสินใจ'
      }
    ],
    takeaway: 'ตัวถอดเสียงคือส่วนที่ง่าย สิ่งที่ทำให้ใช้งานได้จริงคือรู้ว่าใครพูด รับมือกับการพูดแทรก และตรวจว่าทุกขั้นทำงานจริง',
    deeper: {
      lead: 'ครึ่งนี้ตามไฟล์เสียงไปทั้งหกขั้น บอกทุกโมเดลที่ใช้ และเล่าการตัดสินใจสี่ครั้งที่สัญชาตญาณแรกพาไปผิดทาง',
      builtWith: 'FastAPI · pyannote · faster-whisper · Asteroid · WeSpeaker · DeepSeek-V3 · Docker',
      terms: [
        {term: 'Diarization', plain: 'การหาว่าใครกำลังพูด และพูดตอนไหน'},
        {term: 'Overlap', plain: 'ช่วงที่สองคนพูดพร้อมกัน'},
        {term: 'Whisper', plain: 'โมเดล AI สำเร็จรูปที่แปลงเสียงพูดเป็นข้อความ'},
        {term: 'Segment', plain: 'ช่วงสั้นๆ ของไฟล์เสียงที่มีจุดเริ่มและจุดจบ'},
        {term: 'Confidence score', plain: 'ในที่นี้คือเสียงชัดแค่ไหน ไม่ได้บอกว่าคำที่ถอดมาถูกไหม'},
        {term: 'LLM', plain: 'AI ที่ทำงานกับข้อความ ในที่นี้ใช้แก้คำสะกดอย่างเดียว'}
      ]
    },
    nextLead: 'ข้อแรกสำคัญที่สุด เพราะข้อที่เหลือต้องมีคะแนนก่อนถึงจะทำต่อได้',
    next: [
      {title: 'วัดผลกับประชุมภาษาไทยจริง', why: 'ยังไม่มีใครรู้ว่ามันถอดคำผิดกี่คำ หรือติดป้ายคนพูดผิดกี่ครั้ง'},
      {title: 'เทียบผลแบบมีและไม่มีเส้นทางแยกเสียงซ้อน', why: 'ตอนนี้มันทำงานแล้ว แต่ยังไม่ได้วัดว่าช่วยได้แค่ไหน'},
      {title: 'เอาคะแนนความชัดไปเทียบกับจุดที่ผิดจริง', why: 'ตอนนี้บอกได้แค่ว่าเสียงฟังง่ายไหม จะมีประโยชน์กว่ามากถ้าคะแนนต่ำชี้ไปที่คำผิดได้จริง'},
      {title: 'เปิดตัวทดลองให้ใครก็ลองได้', why: 'ตัวที่โฮสต์ไว้ปิดอยู่ คนที่เข้ามาดูจึงต้องเชื่อหน้านี้อย่างเดียว'}
    ]
  }
})

const screens = import.meta.glob<string>('~/assets/ui/meeting-transcription/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>

<template>
  <div class="pt-24 pb-12 lg:pb-24 text-ink">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <header v-reveal="{ y: 40 }">
        <h1 class="text-3xl md:text-4xl font-bold text-ink mb-4">
          {{ copy.heroTitle }}
        </h1>
        <p class="text-lg text-ink-2 leading-relaxed max-w-3xl">
          {{ copy.heroLead }}
        </p>
      </header>

      <ProjectStory :story="story">
        <TranscriptionScene/>
        <SystemScreens :files="screens" slug="meeting-transcription"/>
      </ProjectStory>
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

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <p v-reveal="{ y: 20 }" class="text-sm text-ink-dim mt-8">{{ copy.hosted }}</p>

      <NextSteps :lead="story.nextLead" :steps="story.next"/>
    </div>
  </div>
</template>
