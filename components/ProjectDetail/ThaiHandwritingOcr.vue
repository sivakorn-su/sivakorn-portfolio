<script lang="ts" setup>
import {computed} from 'vue'
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import OcrScene from '~/components/ProjectDetail/OcrScene.vue'
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue'
import LoraAnatomy from '~/components/ProjectDetail/LoraAnatomy.vue'
import HowItWasTrained from '~/components/ProjectDetail/HowItWasTrained.vue'
import PromptContract from '~/components/ProjectDetail/PromptContract.vue'

/**
 * Written from the model card and the published artifacts on the Hub rather
 * than from memory. The evaluation numbers live in HowItWasTrained.vue, beside
 * the gate that decided what they meant.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    sections: {
      model: 'The model', pipeline: 'From page to JSON', lora: 'What a LoRA is',
      made: 'How it was made', prompt: 'The prompt trap', built: 'What I built'
    },
    stack: 'Qwen2.5-VL · Typhoon OCR 7B · PEFT / LoRA · Transformers',
    heroTitle: 'Thai Handwriting OCR — a LoRA on Typhoon OCR 7B',
    heroLead: 'Printed Thai is a solved problem. Handwritten Thai is not: there is no typeface to fall back on, the characters stack above and below the line, and every writer is their own font. This is a LoRA adapter trained on top of Typhoon OCR 7B to read a page of Thai handwriting and return the transcription as JSON.',
    heroNote: 'An adapter rather than a model: the base weights stay where they are, and what ships is the small set of trained matrices that sit on top of them. Published on the Hub under Apache-2.0.',
    pipelineTitle: 'From a page to a JSON key',
    pipelineLead: 'Five stops, and three of them are constraints rather than steps. A fine-tuned adapter only behaves the way its numbers say it does when it is asked the way it was trained.',
    pipelineHint: 'Scroll, and follow the page',
    pipeline: [
      {icon: 'chat', tag: 'Input', title: 'A page of Thai handwriting', body: 'A photograph or scan of something written by hand — the case ordinary OCR is worst at, because there is no typeface to lean on.'},
      {icon: 'vector', tag: '1024px', title: 'Resized to the trained regime', body: 'One megapixel, the resolution the adapter was evaluated at. Feeding it something else is outside what the numbers cover.'},
      {icon: 'prompt', tag: 'Prompt', title: 'The exact prompt it was trained on', body: 'A simplified template with an empty anchor, not the richer one the base package builds. Substituting that prompt makes inference disagree with training.'},
      {icon: 'chip', tag: 'Qwen2.5-VL + LoRA', title: 'The adapter reads it', body: 'A rank-16 LoRA sitting on Typhoon OCR 7B, itself a Qwen2.5-VL-7B. Greedy decoding, 512 new tokens — no sampling, so the same page gives the same answer twice.'},
      {icon: 'braces', tag: 'Output', title: 'One JSON key, every time', body: 'The transcription comes back under natural_text. Across the whole test set it parsed as valid JSON on every sample, which is what makes it callable rather than merely accurate.'}
    ],
    loraTitle: 'What an adapter actually is',
    loraLead: 'Fine-tuning a seven-billion-parameter model usually means owning a seven-billion-parameter model. A LoRA does not: it freezes everything and trains a small pair of matrices beside a chosen few weights. Here is where this one attaches, and how little of the model it is.',
    madeTitle: 'How this was actually made',
    madeLead: 'From the outside, training a model sounds like one step: you train it, the score goes up, you release it. It is not. Most of the work is deciding what to measure, agreeing beforehand what counts as good enough, and then refusing to release the thing when it misses — which is exactly what happened the first time round.',
    promptTitle: 'The prompt is part of the model',
    promptLead: "Typhoon's own package builds a rich prompt: it runs an anchor-text pass over the page and injects the real page dimensions. This adapter was not trained that way. Here are both calls, side by side.",
    builtTitle: 'What I built',
    builtA: 'The model work',
    builtAItems: [
      'Chose the base to build on, prepared the pages and their true text, and trained the adapter on two shared GPUs, saving often enough that an interrupted run resumes instead of restarting.',
      'Wrote down what counted as good enough before training, then held to it when the first attempt cut the error rate and still failed one of the four conditions.',
      'Formed a guess about why, changed the resolution, the mix of the data and the length of the run, and measured the next attempt against the previous one rather than against nothing.'
    ],
    builtB: 'Making it usable by someone else',
    builtBItems: [
      'Fixed how the model is to be called — one megapixel, greedy, 512 tokens — and evaluated inside exactly that, so the published numbers describe a way of using it rather than a hope.',
      'Constrained the answer to a single JSON key and measured whether it parsed, not only whether it read correctly, because a program on the other end cannot recover from prose.',
      "Shipped the trained part alone, and wrote the dataset's train and test overlap into the description so nobody reads the score as a promise it cannot keep."
    ],
    publishedOn: 'Published on the Hub as',
    licence: 'Base model Typhoon OCR 7B; trained on TH-HANDWRITTEN-CPE-OPH2025. Apache-2.0.'
  },
  th: {
    sections: {
      model: 'ตัวโมเดล', pipeline: 'จากหน้ากระดาษสู่ JSON', lora: 'LoRA คืออะไร',
      made: 'ทำขึ้นมายังไง', prompt: 'กับดัก prompt', built: 'ผมทำอะไรบ้าง'
    },
    stack: 'Qwen2.5-VL · Typhoon OCR 7B · PEFT / LoRA · Transformers',
    heroTitle: 'Thai Handwriting OCR — LoRA บน Typhoon OCR 7B',
    heroLead: 'ภาษาไทยที่พิมพ์เป็นปัญหาที่แก้ไปแล้ว ลายมือไทยยังไม่ใช่ เพราะไม่มี typeface ให้ยึด ตัวอักษรซ้อนกันทั้งบนและล่างบรรทัด และคนเขียนแต่ละคนก็เป็นฟอนต์ของตัวเอง นี่คือ LoRA adapter ที่เทรนทับบน Typhoon OCR 7B เพื่ออ่านลายมือไทยหนึ่งหน้าแล้วคืนคำอ่านออกมาเป็น JSON',
    heroNote: 'เป็น adapter ไม่ใช่โมเดล: weight ของ base อยู่ที่เดิม สิ่งที่ปล่อยออกมาคือ matrix ชุดเล็กๆ ที่เทรนแล้วไปวางทับ เผยแพร่บน Hub ภายใต้ Apache-2.0',
    pipelineTitle: 'จากหน้ากระดาษสู่ JSON หนึ่ง key',
    pipelineLead: 'ห้าจุด และสามในนั้นเป็นข้อจำกัดมากกว่าเป็นขั้นตอน adapter ที่ fine-tune มาจะทำงานได้ตามตัวเลขก็ต่อเมื่อถูกถามแบบเดียวกับตอนเทรนเท่านั้น',
    pipelineHint: 'เลื่อนลง แล้วตามหน้ากระดาษไป',
    pipeline: [
      {icon: 'chat', tag: 'Input', title: 'ลายมือไทยหนึ่งหน้า', body: 'รูปถ่ายหรือสแกนของอะไรที่เขียนด้วยมือ — เคสที่ OCR ทั่วไปทำได้แย่ที่สุด เพราะไม่มี typeface ให้ยึด'},
      {icon: 'vector', tag: '1024px', title: 'ย่อให้เท่าตอนเทรน', body: 'หนึ่งล้านพิกเซล คือความละเอียดที่ใช้ตอนวัดผล ป้อนขนาดอื่นเข้าไปก็อยู่นอกขอบเขตที่ตัวเลขครอบคลุม'},
      {icon: 'prompt', tag: 'Prompt', title: 'prompt ตัวเดียวกับตอนเทรนเป๊ะ', body: 'template แบบง่ายที่ anchor ว่าง ไม่ใช่ตัวเต็มที่ package ของ base สร้างให้ สลับ prompt เมื่อไหร่ตอน inference ก็จะไม่ตรงกับตอนเทรน'},
      {icon: 'chip', tag: 'Qwen2.5-VL + LoRA', title: 'adapter อ่านมัน', body: 'LoRA rank 16 วางบน Typhoon OCR 7B ซึ่งตัวมันเองคือ Qwen2.5-VL-7B decode แบบ greedy 512 token ใหม่ ไม่มี sampling หน้าเดิมจึงได้คำตอบเดิมทุกครั้ง'},
      {icon: 'braces', tag: 'Output', title: 'JSON หนึ่ง key ทุกครั้ง', body: 'คำอ่านกลับมาใต้ natural_text ทั้ง test set parse เป็น JSON ผ่านทุกตัวอย่าง ซึ่งเป็นสิ่งที่ทำให้มันเรียกใช้ได้จริง ไม่ใช่แค่แม่น'}
    ],
    loraTitle: 'จริงๆ แล้ว adapter คืออะไร',
    loraLead: 'การ fine-tune โมเดลเจ็ดพันล้านพารามิเตอร์ปกติแปลว่าต้องเป็นเจ้าของโมเดลเจ็ดพันล้านพารามิเตอร์ LoRA ไม่ใช่แบบนั้น: มันแช่แข็งทุกอย่างแล้วเทรน matrix คู่เล็กๆ ไว้ข้างๆ weight ไม่กี่ตัวที่เลือก นี่คือจุดที่ตัวนี้ไปเกาะ และมันเล็กแค่ไหนเมื่อเทียบกับโมเดล',
    madeTitle: 'จริงๆ แล้วทำขึ้นมายังไง',
    madeLead: 'มองจากข้างนอก การเทรนโมเดลฟังดูเหมือนขั้นตอนเดียว: เทรน คะแนนขึ้น ปล่อย ซึ่งไม่ใช่ งานส่วนใหญ่คือการตัดสินใจว่าจะวัดอะไร ตกลงกันไว้ล่วงหน้าว่าแค่ไหนถึงเรียกว่าดีพอ แล้วปฏิเสธที่จะปล่อยตอนมันไม่ถึง — ซึ่งเป็นสิ่งที่เกิดขึ้นจริงในรอบแรก',
    promptTitle: 'prompt เป็นส่วนหนึ่งของโมเดล',
    promptLead: 'package ของ Typhoon เองสร้าง prompt แบบเต็ม: มันรัน anchor-text ผ่านหน้ากระดาษแล้วใส่ขนาดหน้าจริงเข้าไป adapter ตัวนี้ไม่ได้ถูกเทรนมาแบบนั้น นี่คือการเรียกทั้งสองแบบวางคู่กัน',
    builtTitle: 'ผมทำอะไรบ้าง',
    builtA: 'งานฝั่งโมเดล',
    builtAItems: [
      'เลือก base ที่จะต่อยอด เตรียมหน้ากระดาษกับข้อความจริงของมัน แล้วเทรน adapter บน GPU ที่ใช้ร่วมกันสองใบ เซฟถี่พอที่รันที่ถูกขัดจังหวะจะกลับมาต่อได้แทนที่จะเริ่มใหม่',
      'เขียนไว้ก่อนเทรนว่าแค่ไหนถึงเรียกว่าดีพอ แล้วยึดตามนั้นตอนความพยายามรอบแรกลด error rate ได้แต่ยังตกหนึ่งในสี่ข้อ',
      'ตั้งสมมติฐานว่าทำไม เปลี่ยนความละเอียด สัดส่วนข้อมูล และความยาวของการรัน แล้ววัดรอบถัดไปเทียบกับรอบก่อนหน้า ไม่ใช่เทียบกับไม่มีอะไรเลย'
    ],
    builtB: 'ทำให้คนอื่นเอาไปใช้ได้',
    builtBItems: [
      'ล็อกวิธีเรียกโมเดลไว้ — หนึ่งล้านพิกเซล greedy 512 token — แล้ววัดผลภายใต้เงื่อนไขนั้นเป๊ะ ตัวเลขที่เผยแพร่จึงอธิบายวิธีใช้จริง ไม่ใช่ความหวัง',
      'บังคับให้คำตอบอยู่ใน JSON key เดียว แล้ววัดด้วยว่ามัน parse ผ่านไหม ไม่ใช่แค่อ่านถูกไหม เพราะโปรแกรมปลายทางกู้คืนจากร้อยแก้วไม่ได้',
      'ปล่อยเฉพาะส่วนที่เทรน และเขียนเรื่อง train/test ที่ทับกันของ dataset ลงคำอธิบาย จะได้ไม่มีใครอ่านคะแนนเป็นคำสัญญาที่มันให้ไม่ได้'
    ],
    publishedOn: 'เผยแพร่บน Hub ในชื่อ',
    licence: 'Base model คือ Typhoon OCR 7B เทรนบน TH-HANDWRITTEN-CPE-OPH2025 สัญญาอนุญาต Apache-2.0'
  }
})

const screens = import.meta.glob<string>('~/assets/ui/thai-handwriting-ocr/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>

<template>
  <div class="py-12 lg:py-24 text-ink">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" :data-flow-section="copy.sections.model">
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

      <OcrScene class="mt-6"/>
      <SystemScreens class="mt-8" :files="screens" slug="thai-handwriting-ocr"/>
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

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.lora">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.loraTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.loraLead }}
      </p>
      <LoraAnatomy/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.made">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.madeTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.madeLead }}
      </p>
      <HowItWasTrained/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" :data-flow-section="copy.sections.prompt">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.promptTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.promptLead }}
      </p>
      <PromptContract/>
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
        {{ copy.publishedOn }}
        <a class="text-accent hover:underline"
           href="https://huggingface.co/sivakorn-su/typhoon-ocr-7b-thai-handwriting-lora-v1"
           rel="noopener noreferrer" target="_blank">sivakorn-su/typhoon-ocr-7b-thai-handwriting-lora-v1</a>.
        {{ copy.licence }}
      </p>
    </section>
  </div>
</template>

