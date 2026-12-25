<template>
  <div class="py-12 lg:py-24 text-ink">
    <SectionProgress/>

    <div :data-flow-section="copy.sections.platform" class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <section v-reveal="{ y: 40 }" class="bg-surface rounded-lg border border-line-soft p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-accent mb-3">{{ copy.stack }}</p>
        <h1 class="text-3xl md:text-4xl font-bold text-ink mb-6">
          {{ copy.heroTitle }}
        </h1>
        <p class="text-ink-2 leading-relaxed">
          {{ copy.heroLead }}
        </p>
      </section>

      <ChatbotScene class="mt-6"/>
      <SystemScreens class="mt-8" :files="screens" slug="ai-chatbot-platform"/>
    </div>

    <section :data-flow-section="copy.sections.grounded" class="mt-14">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.groundedTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.groundedLead }}
      </p>
      </div>
      <SystemFlow/>
    </section>

    <section :data-flow-section="copy.sections.numbers"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.numbersTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.numbersLead }}
      </p>
      <TokenStream/>
    </section>

    <section :data-flow-section="copy.sections.question"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.questionTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.questionLead }}
      </p>
      <QuestionPath/>
      <QueryJourney/>
    </section>

    <section :data-flow-section="copy.sections.gateway"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        {{ copy.gatewayTitle }}
      </h2>
      <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
        {{ copy.gatewayLead }}
      </p>
      <ModelRouting/>
    </section>

    <section :data-flow-section="copy.sections.built"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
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
    </section>
  </div>
</template>

<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import ChatbotScene from '~/components/ProjectDetail/ChatbotScene.vue'
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue'
import SystemFlow from '~/components/ProjectDetail/SystemFlow.vue'
import TokenStream from '~/components/ProjectDetail/TokenStream.vue'
import QuestionPath from '~/components/ProjectDetail/QuestionPath.vue'
import QueryJourney from '~/components/ProjectDetail/QueryJourney.vue'
import ModelRouting from '~/components/ProjectDetail/ModelRouting.vue'

const {tm} = useI18n()

const copy = tm({
  en: {
    sections: {
      platform: 'The platform', grounded: 'How an answer gets grounded', numbers: 'Text into numbers',
      question: 'One question, end to end', gateway: 'The gateway and the cache', built: 'What I built'
    },
    stack: 'FastAPI · Svelte · LightRAG · Qdrant · LiteLLM · vLLM · LMCache',
    heroTitle: 'AI Chatbot Platform',
    heroLead: "A chatbot platform built for concurrent business use: answers grounded in a private knowledge base, image generation, credit-based usage, and agentic function calling. A Svelte front end sits on a FastAPI backend, with a separate gateway layer deciding which model serves each request.",
    groundedTitle: 'How an answer gets grounded',
    groundedLead: "A model on its own answers from whatever it absorbed in training. Everything below exists to put the company's own documents in front of it instead. Twelve stops, in two halves: the first runs long before anyone asks, the second while someone watches a cursor blink. Keep scrolling and they travel past sideways, one at a time, from the moment a question is typed to the moment the answer comes back.",
    numbersTitle: 'What "turning text into numbers" means',
    numbersLead: 'Two of the stops above hand text to a model and get back a list of numbers. That step carries the whole idea, so it is worth watching happen once.',
    questionTitle: 'One question, end to end',
    questionLead: 'The map above is the system. This is one question moving through it — six stops, spread far enough apart that the distance between them reads as distance. Follow it down, then see what actually came back when it arrived: how close each passage scored, and which of them the answer leaned on.',
    gatewayTitle: 'The gateway, and why self-hosting pays off',
    gatewayLead: 'Serving every request from one hosted model is neither the cheapest nor the most private option. A gateway in front of the model pool makes that a routing decision. Running part of the pool in-house buys something a hosted endpoint cannot: with LMCache behind vLLM, a passage already processed stays a cache hit even when retrieval brings it back in a different position.',
    builtTitle: 'What I built',
    builtA: 'The platform',
    builtAItems: [
      'Designed the chatbot platform to hold up under high concurrent usage.',
      'Added image generation and a credit-based usage system covering every paid action.',
      'Built agentic behaviour on function calling, so the assistant can act rather than only answer.'
    ],
    builtB: 'The retrieval layer',
    builtBItems: [
      'Built the integration layer between the chatbot and its knowledge base on LightRAG: ingestion, entity and relationship extraction, retrieval at query time, and prompt augmentation before the request reaches the model.',
      'Improved answer quality by assessing correctness and feeding the gaps back into the knowledge base, rather than only tuning prompts.',
      'Put a LiteLLM gateway in front of the model pool so hosted and self-hosted models could serve different traffic without changes upstream, and paired vLLM with LMCache so a passage already processed is reused wherever retrieval puts it next, rather than only when the prompt happens to start the same way.'
    ]
  },
  th: {
    sections: {
      platform: 'ตัวแพลตฟอร์ม', grounded: 'คำตอบถูกยึดกับข้อมูลจริงยังไง', numbers: 'ข้อความกลายเป็นตัวเลข',
      question: 'หนึ่งคำถาม ตั้งแต่ต้นจนจบ', gateway: 'gateway กับ cache', built: 'ผมทำอะไรบ้าง'
    },
    stack: 'FastAPI · Svelte · LightRAG · Qdrant · LiteLLM · vLLM · LMCache',
    heroTitle: 'แพลตฟอร์มแชทบอท AI',
    heroLead: 'แพลตฟอร์มแชทบอทที่สร้างมาให้รองรับการใช้งานพร้อมกันจำนวนมากในองค์กร: คำตอบยึดกับคลังความรู้ภายใน มีการสร้างภาพ มีระบบเครดิต และมี agentic function calling หน้าบ้านเป็น Svelte วางบนหลังบ้าน FastAPI โดยมีชั้น gateway แยกต่างหากคอยตัดสินว่าโมเดลไหนจะรับคำขอไหน',
    groundedTitle: 'คำตอบถูกยึดกับข้อมูลจริงได้ยังไง',
    groundedLead: 'โมเดลลำพังตอบจากสิ่งที่มันซึมซับมาตอนเทรน ทุกอย่างข้างล่างนี้มีไว้เพื่อเอาเอกสารของบริษัทเองไปวางตรงหน้ามันแทน สิบสองจุด แบ่งเป็นสองครึ่ง: ครึ่งแรกรันไปนานแล้วก่อนมีใครถาม ครึ่งหลังรันตอนมีคนนั่งมอง cursor กะพริบ เลื่อนต่อไปแล้วมันจะวิ่งผ่านไปทางข้างทีละจุด ตั้งแต่วินาทีที่คำถามถูกพิมพ์จนถึงวินาทีที่คำตอบกลับมา',
    numbersTitle: '"แปลงข้อความเป็นตัวเลข" แปลว่าอะไร',
    numbersLead: 'สองจุดข้างบนส่งข้อความให้โมเดลแล้วได้ลิสต์ตัวเลขกลับมา ขั้นตอนนั้นแบกไอเดียทั้งหมดไว้ เลยคุ้มที่จะดูมันเกิดขึ้นสักครั้ง',
    questionTitle: 'หนึ่งคำถาม ตั้งแต่ต้นจนจบ',
    questionLead: 'แผนที่ข้างบนคือตัวระบบ อันนี้คือคำถามหนึ่งคำถามที่กำลังเดินผ่านมัน — หกจุด วางห่างกันพอที่ระยะระหว่างจุดจะอ่านออกว่าเป็นระยะทาง ตามมันลงไป แล้วดูว่าตอนมันไปถึงได้อะไรกลับมาจริงๆ: แต่ละย่อหน้าได้คะแนนใกล้แค่ไหน และคำตอบพิงอันไหนบ้าง',
    gatewayTitle: 'gateway และทำไมรันเองถึงคุ้ม',
    gatewayLead: 'การเสิร์ฟทุกคำขอจากโมเดล hosted ตัวเดียวไม่ใช่ทั้งทางที่ถูกที่สุดและเป็นส่วนตัวที่สุด การมี gateway อยู่หน้ากองโมเดลทำให้เรื่องนี้กลายเป็นการตัดสินใจเรื่อง routing และการรันบางส่วนของกองเองซื้อสิ่งที่ endpoint แบบ hosted ให้ไม่ได้: เมื่อมี LMCache อยู่หลัง vLLM ย่อหน้าที่ประมวลผลไปแล้วยังเป็น cache hit อยู่ แม้ retrieval จะพามันกลับมาในตำแหน่งที่ต่างออกไป',
    builtTitle: 'ผมทำอะไรบ้าง',
    builtA: 'ตัวแพลตฟอร์ม',
    builtAItems: [
      'ออกแบบแพลตฟอร์มแชทบอทให้ทนการใช้งานพร้อมกันจำนวนมาก',
      'เพิ่มการสร้างภาพและระบบเครดิตที่ครอบคลุมทุกการกระทำที่มีค่าใช้จ่าย',
      'สร้างพฤติกรรมแบบ agentic บน function calling ผู้ช่วยจึงลงมือทำได้ ไม่ใช่แค่ตอบ'
    ],
    builtB: 'ชั้น retrieval',
    builtBItems: [
      'สร้างชั้นเชื่อมระหว่างแชทบอทกับคลังความรู้บน LightRAG: การนำเข้าเอกสาร การสกัด entity และความสัมพันธ์ การค้นตอนมีคำถาม และการเติม prompt ก่อนคำขอจะถึงโมเดล',
      'ยกคุณภาพคำตอบด้วยการประเมินความถูกต้องแล้วป้อนช่องว่างกลับเข้าคลังความรู้ แทนที่จะจูนแต่ prompt',
      'วาง LiteLLM gateway ไว้หน้ากองโมเดล โมเดล hosted กับที่รันเองจึงรับ traffic คนละแบบได้โดยไม่ต้องแก้อะไรฝั่งบน และจับ vLLM คู่กับ LMCache ย่อหน้าที่ประมวลผลไปแล้วจึงถูกใช้ซ้ำไม่ว่า retrieval จะวางมันไว้ตรงไหน ไม่ใช่เฉพาะตอนที่ prompt บังเอิญขึ้นต้นเหมือนกัน'
    ]
  }
})

const screens = import.meta.glob<string>('~/assets/ui/ai-chatbot-platform/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>
