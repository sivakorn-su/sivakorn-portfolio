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
        <ChatbotScene/>
        <SystemScreens :files="screens" slug="ai-chatbot-platform"/>
      </ProjectStory>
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

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <NextSteps :lead="story.nextLead" :steps="story.next"/>
    </div>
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
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue'
import NextSteps from '~/components/ProjectDetail/NextSteps.vue'
import type {ProjectStory as Story} from '~/types/projectStory'

const {tm} = useI18n()

const copy = tm({
  en: {
    sections: {
      grounded: 'How an answer gets grounded', numbers: 'Text into numbers',
      question: 'One question, end to end', gateway: 'The gateway and the cache'
    },
    heroTitle: 'AI Chatbot Platform',
    heroLead: 'A chat assistant for a company. Ask in everyday language, and it answers from the company\'s own documents and shows which passages it used.',
    groundedTitle: 'How an answer gets grounded',
    groundedLead: "A model on its own answers from whatever it absorbed in training. Everything below exists to put the company's own documents in front of it instead. Twelve stops, in two halves: the first runs long before anyone asks, the second while someone watches a cursor blink. Keep scrolling and they travel past sideways, one at a time, from the moment a question is typed to the moment the answer comes back.",
    numbersTitle: 'What "turning text into numbers" means',
    numbersLead: 'Two of the stops above hand text to a model and get back a list of numbers. That step carries the whole idea, so it is worth watching happen once.',
    questionTitle: 'One question, end to end',
    questionLead: 'The map above is the system. This is one question moving through it — six stops, spread far enough apart that the distance between them reads as distance. Follow it down, then see what actually came back when it arrived: how close each passage scored, and which of them the answer leaned on.',
    gatewayTitle: 'The gateway, and why self-hosting pays off',
    gatewayLead: 'Serving every request from one hosted model is neither the cheapest nor the most private option. A gateway in front of the model pool makes that a routing decision. Running part of the pool in-house buys something a hosted endpoint cannot: with LMCache behind vLLM, a passage already processed stays a cache hit even when retrieval brings it back in a different position.'
  },
  th: {
    sections: {
      grounded: 'คำตอบถูกยึดกับข้อมูลจริงยังไง', numbers: 'ข้อความกลายเป็นตัวเลข',
      question: 'หนึ่งคำถาม ตั้งแต่ต้นจนจบ', gateway: 'gateway กับ cache'
    },
    heroTitle: 'แพลตฟอร์มแชทบอท AI',
    heroLead: 'ผู้ช่วยแชทสำหรับองค์กร ถามด้วยภาษาพูดธรรมดา แล้วได้คำตอบจากเอกสารของบริษัทเอง พร้อมบอกว่าอ้างอิงจากย่อหน้าไหน',
    groundedTitle: 'คำตอบถูกยึดกับข้อมูลจริงได้ยังไง',
    groundedLead: 'โมเดลลำพังตอบจากสิ่งที่มันซึมซับมาตอนเทรน ทุกอย่างข้างล่างนี้มีไว้เพื่อเอาเอกสารของบริษัทเองไปวางตรงหน้ามันแทน สิบสองจุด แบ่งเป็นสองครึ่ง: ครึ่งแรกรันไปนานแล้วก่อนมีใครถาม ครึ่งหลังรันตอนมีคนนั่งมอง cursor กะพริบ เลื่อนต่อไปแล้วมันจะวิ่งผ่านไปทางข้างทีละจุด ตั้งแต่วินาทีที่คำถามถูกพิมพ์จนถึงวินาทีที่คำตอบกลับมา',
    numbersTitle: '"แปลงข้อความเป็นตัวเลข" แปลว่าอะไร',
    numbersLead: 'สองจุดข้างบนส่งข้อความให้โมเดลแล้วได้ลิสต์ตัวเลขกลับมา ขั้นตอนนั้นแบกไอเดียทั้งหมดไว้ เลยคุ้มที่จะดูมันเกิดขึ้นสักครั้ง',
    questionTitle: 'หนึ่งคำถาม ตั้งแต่ต้นจนจบ',
    questionLead: 'แผนที่ข้างบนคือตัวระบบ อันนี้คือคำถามหนึ่งคำถามที่กำลังเดินผ่านมัน — หกจุด วางห่างกันพอที่ระยะระหว่างจุดจะอ่านออกว่าเป็นระยะทาง ตามมันลงไป แล้วดูว่าตอนมันไปถึงได้อะไรกลับมาจริงๆ: แต่ละย่อหน้าได้คะแนนใกล้แค่ไหน และคำตอบพิงอันไหนบ้าง',
    gatewayTitle: 'gateway และทำไมรันเองถึงคุ้ม',
    gatewayLead: 'การเสิร์ฟทุกคำขอจากโมเดล hosted ตัวเดียวไม่ใช่ทั้งทางที่ถูกที่สุดและเป็นส่วนตัวที่สุด การมี gateway อยู่หน้ากองโมเดลทำให้เรื่องนี้กลายเป็นการตัดสินใจเรื่อง routing และการรันบางส่วนของกองเองซื้อสิ่งที่ endpoint แบบ hosted ให้ไม่ได้: เมื่อมี LMCache อยู่หลัง vLLM ย่อหน้าที่ประมวลผลไปแล้วยังเป็น cache hit อยู่ แม้ retrieval จะพามันกลับมาในตำแหน่งที่ต่างออกไป'
  }
})

/**
 * The platform's speed and answer quality have no published measurements, so
 * every trial here is a design choice and is labelled as one.
 */
const story = tm<Story>({
  en: {
    analogy: 'It is a new colleague who looks things up before answering. They walk to the filing cabinet, pull out the right pages, and show you which ones they used.',
    problem: 'A general chatbot only knows what it read while it was being trained. It has not seen your company\'s policies, and when it does not know, it may still give a confident answer.',
    does: 'It looks up the passages that matter in the company\'s documents first, then hands them to the AI together with the question. It can also create images and carry out tasks.',
    now: 'Built to serve many people in a company at once. I have no published figures for its speed or answer quality, so this page shows how it works instead of a score.',
    done: [
      {did: 'Connected the chat to the company\'s own documents.', got: 'Answers come from the company\'s text, with the passages listed underneath, instead of from the AI\'s memory.', tech: 'LightRAG · Qdrant'},
      {did: 'Put one gateway in front of every AI model.', got: 'A model can be added or swapped without rewriting the app, and work that should stay in-house goes to a model we run ourselves.', tech: 'LiteLLM · OpenRouter · vLLM'},
      {did: 'Gave every paid action a price in credits, checked before it runs.', got: 'A request that cannot be paid for never reaches an AI model, so costs do not run away.', tech: 'FastAPI'},
      {did: 'Added image creation, and let the assistant call other tools.', got: 'It can get a task done, not only talk about it.', tech: 'Function calling'}
    ],
    trials: [
      {
        kind: 'choice',
        title: 'What do you do when an answer is wrong?',
        obvious: 'Reword the instructions given to the AI until the answer looks right.',
        trouble: 'If the document it needs is missing, no wording will make the answer appear.',
        instead: 'Checked whether answers were correct, then added what was missing to the documents.'
      },
      {
        kind: 'choice',
        title: 'One AI model, or several?',
        obvious: 'Send every question to one big model from one provider.',
        trouble: 'That is neither the cheapest route nor the most private one.',
        instead: 'Put a pool of hosted and self-run models behind one door, so each request can take the route that suits it.'
      },
      {
        kind: 'choice',
        title: 'How do you avoid reading the same page twice?',
        obvious: 'Reuse earlier work when two requests begin in exactly the same way.',
        trouble: 'Each question brings back different pages in a different order, so requests rarely begin the same way.',
        instead: 'Added a layer that remembers a page wherever it appears. Its makers report large gains, but I have not measured it on this platform.'
      }
    ],
    takeaway: 'The whole design rests on one idea: find the right page before the AI starts writing, instead of hoping for a cleverer AI.',
    deeper: {
      lead: 'This half follows a question through every part of the system, then shows how the AI models are shared and how repeated work is avoided.',
      builtWith: 'FastAPI · Svelte · LightRAG · Qdrant · LiteLLM · vLLM · LMCache',
      terms: [
        {term: 'Retrieval (RAG)', plain: 'Looking up the right passages first, then letting the AI answer from them.'},
        {term: 'Embedding, or vector', plain: 'A list of numbers that stands for meaning. Texts with similar meaning get similar numbers.'},
        {term: 'Vector database', plain: 'A store that finds text by meaning instead of by exact words. Here, Qdrant.'},
        {term: 'Gateway', plain: 'One front door for all the AI models, which decides who answers.'},
        {term: 'Token', plain: 'The small pieces, often part of a word, that an AI reads and writes in.'},
        {term: 'Cache', plain: 'Keeping work that is already done so it does not have to be done again.'}
      ]
    },
    nextLead: 'All three close the same gap: the platform works, but I cannot yet show how well in numbers.',
    next: [
      {title: 'Keep a fixed set of real questions, and mark every answer', why: 'there is no published score for correctness. A fixed set would show whether a change helped or hurt.'},
      {title: 'Time the same questions with and without the cache', why: 'the gain is known only from its makers\' own test, on their machines.'},
      {title: 'Run a load test, and publish how many people it can serve at once', why: 'it was designed for many users at the same time, but this page has no measured limit to show.'}
    ]
  },
  th: {
    analogy: 'เหมือนเพื่อนร่วมงานใหม่ที่เปิดหาก่อนตอบ เดินไปที่ตู้เอกสาร หยิบหน้าที่เกี่ยวข้องออกมา แล้วบอกเราว่าใช้หน้าไหนบ้าง',
    problem: 'แชทบอททั่วไปรู้แค่สิ่งที่เคยอ่านตอนถูกเทรน มันไม่เคยเห็นระเบียบของบริษัทเรา และตอนที่ไม่รู้ มันก็อาจตอบอย่างมั่นใจอยู่ดี',
    does: 'ค้นย่อหน้าที่เกี่ยวข้องในเอกสารของบริษัทก่อน แล้วส่งให้ AI พร้อมกับคำถาม นอกจากตอบคำถามแล้วยังสร้างภาพและลงมือทำงานแทนได้',
    now: 'ออกแบบให้คนจำนวนมากในองค์กรใช้พร้อมกัน แต่ยังไม่มีตัวเลขความเร็วหรือคุณภาพคำตอบที่เผยแพร่ได้ หน้านี้จึงเล่าว่ามันทำงานยังไงแทนการโชว์คะแนน',
    done: [
      {did: 'ต่อแชทเข้ากับเอกสารของบริษัทเอง', got: 'คำตอบมาจากข้อความของบริษัท พร้อมรายการย่อหน้าที่ใช้อยู่ข้างใต้ ไม่ได้มาจากความจำของ AI', tech: 'LightRAG · Qdrant'},
      {did: 'วางประตูกลางไว้หน้าโมเดล AI ทุกตัว', got: 'เพิ่มหรือเปลี่ยนโมเดลได้โดยไม่ต้องเขียนแอปใหม่ และงานที่ควรอยู่ในบ้านก็ส่งไปโมเดลที่รันเอง', tech: 'LiteLLM · OpenRouter · vLLM'},
      {did: 'คิดเครดิตให้ทุกการใช้งานที่มีค่าใช้จ่าย และตรวจก่อนเริ่มทำ', got: 'คำขอที่เครดิตไม่พอจะไปไม่ถึงโมเดล AI เลย ค่าใช้จ่ายจึงไม่บานปลาย', tech: 'FastAPI'},
      {did: 'เพิ่มการสร้างภาพ และให้ผู้ช่วยเรียกใช้เครื่องมืออื่นได้', got: 'มันทำงานให้เสร็จได้ ไม่ใช่แค่คุยเรื่องงาน', tech: 'Function calling'}
    ],
    trials: [
      {
        kind: 'choice',
        title: 'ถ้าคำตอบผิด ต้องแก้ตรงไหน?',
        obvious: 'แก้คำสั่งที่ส่งให้ AI ไปเรื่อยๆ จนกว่าคำตอบจะดูถูก',
        trouble: 'ถ้าเอกสารที่ต้องใช้ไม่มีอยู่ตั้งแต่แรก เขียนคำสั่งดีแค่ไหนคำตอบก็ไม่โผล่มา',
        instead: 'ตรวจว่าคำตอบถูกไหม แล้วเติมสิ่งที่ขาดเข้าไปในคลังเอกสาร'
      },
      {
        kind: 'choice',
        title: 'ใช้ AI ตัวเดียว หรือหลายตัว?',
        obvious: 'ส่งทุกคำถามไปหาโมเดลใหญ่ตัวเดียวจากเจ้าเดียว',
        trouble: 'ไม่ใช่ทั้งทางที่ถูกที่สุด และไม่ใช่ทางที่เป็นส่วนตัวที่สุด',
        instead: 'เอาโมเดลที่เช่าใช้กับโมเดลที่รันเองมาไว้หลังประตูเดียว แต่ละคำขอจึงไปทางที่เหมาะกับมันได้'
      },
      {
        kind: 'choice',
        title: 'ทำยังไงไม่ให้อ่านหน้าเดิมซ้ำ?',
        obvious: 'ใช้งานเก่าซ้ำเมื่อสองคำขอขึ้นต้นเหมือนกันเป๊ะ',
        trouble: 'แต่ละคำถามได้หน้าเอกสารคนละชุด เรียงคนละลำดับ เลยแทบไม่เคยขึ้นต้นเหมือนกัน',
        instead: 'เพิ่มชั้นที่จำหน้าเดิมได้ไม่ว่ามันจะอยู่ตรงไหน ผู้พัฒนาบอกว่าเร็วขึ้นมาก แต่ผมยังไม่ได้วัดบนแพลตฟอร์มนี้'
      }
    ],
    takeaway: 'ทั้งระบบตั้งอยู่บนความคิดเดียว: หาหน้าที่ถูกให้เจอก่อน AI จะเริ่มเขียน แทนที่จะหวังพึ่ง AI ที่ฉลาดกว่า',
    deeper: {
      lead: 'ครึ่งนี้ตามคำถามหนึ่งข้อผ่านทุกส่วนของระบบ แล้วเล่าว่าแบ่งงานให้โมเดล AI ยังไง และเลี่ยงการทำงานซ้ำยังไง',
      builtWith: 'FastAPI · Svelte · LightRAG · Qdrant · LiteLLM · vLLM · LMCache',
      terms: [
        {term: 'Retrieval (RAG)', plain: 'ค้นย่อหน้าที่เกี่ยวข้องมาก่อน แล้วค่อยให้ AI ตอบจากสิ่งนั้น'},
        {term: 'Embedding หรือ vector', plain: 'ชุดตัวเลขที่ใช้แทนความหมาย ข้อความที่ความหมายใกล้กันจะได้ตัวเลขใกล้กัน'},
        {term: 'Vector database', plain: 'ที่เก็บข้อมูลที่ค้นจากความหมาย ไม่ใช่จากคำที่ตรงกันเป๊ะ ในที่นี้คือ Qdrant'},
        {term: 'Gateway', plain: 'ประตูหน้าบานเดียวของโมเดล AI ทุกตัว คอยเลือกว่าใครจะเป็นคนตอบ'},
        {term: 'Token', plain: 'ชิ้นเล็กๆ ที่มักเป็นแค่ส่วนหนึ่งของคำ เป็นหน่วยที่ AI ใช้อ่านและเขียน'},
        {term: 'Cache', plain: 'การเก็บงานที่ทำไปแล้วไว้ จะได้ไม่ต้องทำใหม่'}
      ]
    },
    nextLead: 'ทั้งสามข้อปิดช่องว่างเดียวกัน: แพลตฟอร์มใช้งานได้ แต่ยังโชว์เป็นตัวเลขไม่ได้ว่าดีแค่ไหน',
    next: [
      {title: 'เก็บชุดคำถามจริงไว้ชุดหนึ่ง แล้วตรวจให้คะแนนทุกคำตอบ', why: 'ยังไม่มีคะแนนความถูกต้องที่เผยแพร่ได้ ถ้ามีชุดคำถามที่คงที่ จะเห็นว่าแก้แล้วดีขึ้นหรือแย่ลง'},
      {title: 'จับเวลาคำถามชุดเดียวกัน แบบมีและไม่มี cache', why: 'ตัวเลขที่รู้ตอนนี้มาจากการทดสอบของผู้พัฒนาเอง บนเครื่องของเขา'},
      {title: 'ทดสอบโหลด แล้วบอกให้ชัดว่ารับคนพร้อมกันได้กี่คน', why: 'ระบบออกแบบมาให้คนใช้พร้อมกันจำนวนมาก แต่หน้านี้ยังไม่มีขีดจำกัดที่วัดจริงให้โชว์'}
    ]
  }
})

const screens = import.meta.glob<string>('~/assets/ui/ai-chatbot-platform/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>
