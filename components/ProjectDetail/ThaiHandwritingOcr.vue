<script lang="ts" setup>
import {computed} from 'vue'
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import OcrScene from '~/components/ProjectDetail/OcrScene.vue'
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue'
import LoraAnatomy from '~/components/ProjectDetail/LoraAnatomy.vue'
import HowItWasTrained from '~/components/ProjectDetail/HowItWasTrained.vue'
import PromptContract from '~/components/ProjectDetail/PromptContract.vue'
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue'
import NextSteps from '~/components/ProjectDetail/NextSteps.vue'
import type {ProjectStory as Story} from '~/types/projectStory'

/**
 * Written from the model card and the published artifacts on the Hub rather
 * than from memory. The evaluation numbers live in HowItWasTrained.vue, beside
 * the gate that decided what they meant.
 *
 * The trials in the story are read from each branch's own metrics.json. One
 * yardstick runs through them: 559 test images, 1024px, greedy decoding. Two
 * sit on other image sets and must never be chained to it: the first run (100
 * images at 768px) and everything on the later, repeat-free exams.
 */

const {tm} = useI18n()

const copy = tm({
  en: {
    sections: {
      pipeline: 'From page to JSON', lora: 'What a LoRA is',
      made: 'How it was made', prompt: 'The prompt trap'
    },
    heroTitle: 'Thai Handwriting OCR: turning handwriting into text',
    heroLead: 'Take a photo of Thai handwriting and get back text you can search, copy and edit. I taught an existing AI model to do this better, tested each version before letting it out, and published the one that passed.',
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
    publishedOn: 'Published on the Hub as',
    licence: 'Base model Typhoon OCR 7B; trained on TH-HANDWRITTEN-CPE-OPH2025. Apache-2.0.'
  },
  th: {
    sections: {
      pipeline: 'จากหน้ากระดาษสู่ JSON', lora: 'LoRA คืออะไร',
      made: 'ทำขึ้นมายังไง', prompt: 'กับดัก prompt'
    },
    heroTitle: 'Thai Handwriting OCR: อ่านลายมือไทยให้เป็นข้อความ',
    heroLead: 'ถ่ายรูปลายมือไทย แล้วได้ข้อความที่ค้นหา คัดลอก และแก้ไขต่อได้ ผมสอนโมเดล AI ที่มีอยู่แล้วให้อ่านได้ดีขึ้น ทดสอบแต่ละเวอร์ชันก่อนปล่อย แล้วเผยแพร่ตัวที่ผ่าน',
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
    publishedOn: 'เผยแพร่บน Hub ในชื่อ',
    licence: 'Base model คือ Typhoon OCR 7B เทรนบน TH-HANDWRITTEN-CPE-OPH2025 สัญญาอนุญาต Apache-2.0'
  }
})

const story = tm<Story>({
  en: {
    analogy: 'A student who already reads printed books well is given 2,234 pictures of handwriting to practise on. Then comes an exam: 559 pictures kept aside, marked the same way every time.',
    problem: 'Computers read printed Thai well. Handwriting is harder. Everyone writes differently, and Thai puts vowels and tone marks above and below the line, where one small slip changes the word.',
    does: 'You give it a picture of handwriting and it gives you the text, in a form another program can use straight away.',
    now: 'It is published and free to download. It gets about 13 characters in 100 wrong, on a test that shares some sentences with its practice set. Unfamiliar writing is harder, and so are long passages.',
    facts: [
      {value: '28 → 13', label: 'wrong characters per 100, original model against the published version'},
      {value: '559', label: 'test pictures behind that figure'},
      {value: '0', label: 'answers in that test that a program could not read'},
      {value: '190 MB', label: 'size of the part I trained and published'}
    ],
    done: [
      {did: 'Split a public set of handwriting: 2,234 pictures to learn from, 559 held back as the exam.', got: 'Versions can be compared fairly, because they sit the same exam.', tech: 'TH-HANDWRITTEN-CPE-OPH2025'},
      {did: 'Trained a small add-on instead of a whole new model.', got: 'The add-on is about 190 MB, small enough to share, and the original model stays untouched.', tech: 'LoRA rank 16 on Typhoon OCR 7B, two Tesla T4 GPUs'},
      {did: 'Wrote down what counts as good enough before training, not after.', got: 'The first version cut mistakes by almost half and still was not released, because 1 answer in 100 came back broken.'},
      {did: 'Published the version that passed, with its known weakness in the description.', got: 'Anyone can use it, and can see what the score does and does not promise.', tech: 'Hugging Face Hub, Apache-2.0'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'dropped', chip: 'Yes, but not released',
        title: 'Does a short, cheap training run help at all?',
        tried: 'A quick first run on small pictures, before spending more time on the idea.',
        result: 'Mistakes fell by almost half. One answer in 100 came back in a form a program could not read.',
        so: 'Not released. Kept as proof that the idea works.',
        bars: {unit: 'Wrong characters per 100, lower is better', rows: [
          {name: 'Original model', value: 28.5, shown: '28.5'},
          {name: 'After the short run', value: 15.3, shown: '15.3', best: true}
        ]},
        basis: '100 test pictures at 768px, compared with the original model.'
      },
      {
        kind: 'measured', verdict: 'used', chip: 'Yes, on average',
        title: 'Do larger pictures and longer training help?',
        tried: 'The first version learned from small pictures for 100 steps. I gave it larger pictures, and trained for 200 and then 300 steps.',
        result: 'Mistakes fell each time on average, but a few long passages got much worse.',
        so: 'Every version after this uses both. Two things changed after the first version, so only the step from 200 to 300 shows what longer training does by itself.',
        bars: {unit: 'Wrong characters per 100, lower is better', rows: [
          {name: 'Original model', value: 27.7, shown: '27.7'},
          {name: 'Small pictures, 100 steps', value: 15.6, shown: '15.6'},
          {name: 'Larger, 200 steps', value: 14.4, shown: '14.4'},
          {name: 'Larger, 300 steps', value: 13.6, shown: '13.6', best: true}
        ]},
        basis: 'all 559 test pictures at 1024px. This is the exam used for every version below, except where it says otherwise.'
      },
      {
        kind: 'measured', verdict: 'used', chip: 'Used, benefit not proven',
        title: 'Does a more balanced practice set help?',
        tried: 'One kind of sample made up too much of the practice set, so I kept a quarter of it. Then I repeated the same recipe twice more to see whether the result was luck.',
        result: 'The first run got 13.4 and passed every check. The two repeats got 13.7 and 14.1, and failed the check on long passages.',
        so: 'Released the run that passed. The average of the three is no better than leaving the set alone, so I do not claim that balancing is what helped.',
        bars: {unit: 'Wrong characters per 100, lower is better', rows: [
          {name: 'Not balanced', value: 13.6, shown: '13.6'},
          {name: 'Balanced, run 1 (published)', value: 13.4, shown: '13.4', best: true},
          {name: 'Balanced, run 2', value: 14.1, shown: '14.1'},
          {name: 'Balanced, run 3', value: 13.7, shown: '13.7'}
        ]},
        basis: 'the same 559 test pictures, 300 steps each.'
      },
      {
        kind: 'measured', verdict: 'dropped', chip: 'No, only equal',
        title: 'Does more handwriting from a bigger collection help?',
        tried: 'Added pictures from a larger public collection, in three different amounts.',
        result: 'From 13.4 to 14.5 depending on the amount. The best one also passed every check, level with the published version.',
        so: 'Kept as a runner-up on its own branch. It was not better, only equal.',
        basis: 'the same 559 test pictures, 300 steps each.'
      },
      {
        kind: 'measured', verdict: 'open',
        title: 'Is it reading, or remembering?',
        tried: 'Some sentences appear in both the practice pictures and the exam. So I built a new exam where no sentence repeats, and trained again from the start for 1,500 steps.',
        result: 'Mistakes went from 9.1 to 8.1 in 100, but a few long passages got much worse. On a second, harder collection it went from 61.6 to 55.1, still more than half wrong.',
        so: 'Neither was released. The harder collection shows the limit most clearly.',
        basis: '916 pictures, and 902 for the harder collection, compared with the earlier add-on. These are different exams, so do not compare them with the 13.4 above.'
      }
    ],
    takeaway: 'Teaching the model halved its mistakes. After that, every adjustment moved the score by about one point, which is close to luck. The next real gain has to come from long passages and unfamiliar handwriting.',
    deeper: {
      lead: 'This half shows how a picture becomes text, what exactly was trained, and the checks each version had to pass. You do not need it to understand the project.',
      builtWith: 'Qwen2.5-VL · Typhoon OCR 7B · PEFT / LoRA · Transformers',
      terms: [
        {term: 'OCR', plain: 'Turning a picture of writing into text a computer can edit.'},
        {term: 'LoRA, or adapter', plain: 'A small add-on trained beside a big model, so the big model itself never changes.'},
        {term: 'Base model', plain: 'The big model somebody else already made. Here, Typhoon OCR 7B.'},
        {term: 'Character error rate (CER)', plain: 'The share of characters read wrong. 0.13 means about 13 in 100.'},
        {term: 'JSON', plain: 'A tidy text format that other programs can read without guessing.'},
        {term: 'Prompt', plain: 'The instruction sent to the model together with the picture.'}
      ]
    },
    nextLead: 'Each step answers a weakness the tests above exposed.',
    next: [
      {title: 'Work on long passages first', why: 'short texts get about 3 characters in 100 wrong, and long ones about 22. That is where most of the remaining mistakes are.'},
      {title: 'Teach it more kinds of handwriting', why: 'on the harder collection it still gets more than half wrong, so it does not yet cope with writing unlike its practice set.'},
      {title: 'Repeat each recipe several times before choosing', why: 'the same recipe gave anything from 13.4 to 14.1. One good run can be luck.'},
      {title: 'Test it on whole forms and documents', why: 'every test so far uses single pieces of handwriting. Full pages with boxes and tables have not been tried.'}
    ]
  },
  th: {
    analogy: 'เหมือนนักเรียนที่อ่านตัวพิมพ์คล่องอยู่แล้ว ได้รูปลายมือไปฝึกอ่าน 2,234 รูป แล้วเข้าสอบด้วยอีก 559 รูปที่เก็บแยกไว้ ตรวจด้วยเกณฑ์เดิมทุกครั้ง',
    problem: 'คอมพิวเตอร์อ่านภาษาไทยที่พิมพ์ได้ดี แต่ลายมือยากกว่ามาก แต่ละคนเขียนไม่เหมือนกัน แถมไทยมีสระกับวรรณยุกต์อยู่บนและล่างบรรทัด พลาดนิดเดียวความหมายก็เปลี่ยน',
    does: 'ส่งรูปลายมือเข้าไป ได้ข้อความกลับมา ในรูปแบบที่โปรแกรมอื่นเอาไปใช้ต่อได้ทันที',
    now: 'เผยแพร่แล้ว โหลดไปใช้ได้ฟรี อ่านผิดประมาณ 13 ตัวใน 100 ตัวอักษร โดยวัดจากข้อสอบที่มีบางประโยคซ้ำกับชุดฝึก ลายมือที่ไม่คุ้นและข้อความยาวๆ จึงยากกว่านี้',
    facts: [
      {value: '28 → 13', label: 'ตัวอักษรที่ผิดต่อ 100 ตัว โมเดลเดิมเทียบกับเวอร์ชันที่เผยแพร่'},
      {value: '559', label: 'รูปในข้อสอบที่ใช้วัดตัวเลขนี้'},
      {value: '0', label: 'คำตอบในข้อสอบนี้ที่โปรแกรมอ่านต่อไม่ได้'},
      {value: '190 MB', label: 'ขนาดของส่วนที่ผมเทรนและเผยแพร่'}
    ],
    done: [
      {did: 'แบ่งชุดลายมือสาธารณะ: 2,234 รูปไว้ฝึก อีก 559 รูปเก็บไว้เป็นข้อสอบ', got: 'เทียบแต่ละเวอร์ชันได้อย่างยุติธรรม เพราะทำข้อสอบชุดเดียวกัน', tech: 'TH-HANDWRITTEN-CPE-OPH2025'},
      {did: 'เทรนแค่ส่วนเสริมเล็กๆ แทนที่จะสร้างโมเดลใหม่ทั้งตัว', got: 'ส่วนเสริมหนักประมาณ 190 MB เล็กพอจะแจกต่อได้ และโมเดลเดิมไม่ถูกแตะ', tech: 'LoRA rank 16 บน Typhoon OCR 7B, Tesla T4 สองใบ'},
      {did: 'เขียนเกณฑ์ว่าแค่ไหนถึงเรียกว่าดีพอไว้ก่อนเทรน ไม่ใช่หลังเทรน', got: 'เวอร์ชันแรกอ่านผิดน้อยลงเกือบครึ่ง แต่ก็ยังไม่ปล่อย เพราะคำตอบเสีย 1 ใน 100'},
      {did: 'เผยแพร่เวอร์ชันที่ผ่านเกณฑ์ พร้อมเขียนจุดอ่อนที่รู้ไว้ในคำอธิบาย', got: 'ใครก็เอาไปใช้ได้ และเห็นชัดว่าคะแนนนี้รับประกันอะไร ไม่รับประกันอะไร', tech: 'Hugging Face Hub, Apache-2.0'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'dropped', chip: 'ช่วย แต่ยังไม่ปล่อย',
        title: 'เทรนสั้นๆ แบบประหยัด ช่วยได้จริงไหม?',
        tried: 'รันรอบแรกแบบเร็วๆ ด้วยรูปขนาดเล็ก ก่อนจะลงเวลากับไอเดียนี้มากกว่านี้',
        result: 'อ่านผิดน้อยลงเกือบครึ่ง แต่มี 1 คำตอบใน 100 ที่โปรแกรมเอาไปใช้ต่อไม่ได้',
        so: 'ไม่ปล่อย เก็บไว้เป็นหลักฐานว่าไอเดียนี้ไปต่อได้',
        bars: {unit: 'ตัวอักษรที่ผิดต่อ 100 ตัว ยิ่งน้อยยิ่งดี', rows: [
          {name: 'โมเดลเดิม', value: 28.5, shown: '28.5'},
          {name: 'หลังเทรนสั้นๆ', value: 15.3, shown: '15.3', best: true}
        ]},
        basis: 'รูปทดสอบ 100 รูป ขนาด 768px เทียบกับโมเดลเดิม'
      },
      {
        kind: 'measured', verdict: 'used', chip: 'ช่วย โดยเฉลี่ย',
        title: 'รูปใหญ่ขึ้นและเทรนนานขึ้น ช่วยไหม?',
        tried: 'เวอร์ชันแรกฝึกจากรูปเล็ก 100 steps ผมเลยให้รูปใหญ่ขึ้น แล้วเทรน 200 และ 300 steps',
        result: 'ผิดน้อยลงทุกครั้งโดยเฉลี่ย แต่ข้อความยาวบางอันกลับแย่ลงมาก',
        so: 'เวอร์ชันหลังจากนี้ใช้ทั้งสองอย่าง แต่หลังเวอร์ชันแรกเปลี่ยนสองอย่างพร้อมกัน จึงมีแค่ช่วง 200 ไป 300 ที่บอกผลของการเทรนนานขึ้นล้วนๆ',
        bars: {unit: 'ตัวอักษรที่ผิดต่อ 100 ตัว ยิ่งน้อยยิ่งดี', rows: [
          {name: 'โมเดลเดิม', value: 27.7, shown: '27.7'},
          {name: 'รูปเล็ก 100 steps', value: 15.6, shown: '15.6'},
          {name: 'รูปใหญ่ 200 steps', value: 14.4, shown: '14.4'},
          {name: 'รูปใหญ่ 300 steps', value: 13.6, shown: '13.6', best: true}
        ]},
        basis: 'รูปทดสอบครบทั้ง 559 รูป ขนาด 1024px เป็นข้อสอบชุดที่ใช้กับทุกเวอร์ชันข้างล่าง ยกเว้นข้อที่บอกไว้เป็นอย่างอื่น'
      },
      {
        kind: 'measured', verdict: 'used', chip: 'ใช้ แต่ยังพิสูจน์ไม่ได้ว่าช่วย',
        title: 'ปรับชุดฝึกให้สมดุลขึ้น ช่วยไหม?',
        tried: 'ตัวอย่างแบบหนึ่งมีเยอะเกินไปในชุดฝึก เลยเก็บไว้แค่หนึ่งในสี่ แล้วทำสูตรเดิมซ้ำอีกสองรอบเพื่อดูว่าผลที่ได้เป็นโชคหรือเปล่า',
        result: 'รอบแรกได้ 13.4 และผ่านทุกเกณฑ์ ส่วนอีกสองรอบได้ 13.7 กับ 14.1 และตกเกณฑ์เรื่องข้อความยาว',
        so: 'ปล่อยรอบที่ผ่าน แต่ค่าเฉลี่ยสามรอบไม่ได้ดีกว่าการไม่ปรับเลย ผมจึงไม่อ้างว่าการปรับสมดุลคือสิ่งที่ช่วย',
        bars: {unit: 'ตัวอักษรที่ผิดต่อ 100 ตัว ยิ่งน้อยยิ่งดี', rows: [
          {name: 'ไม่ปรับ', value: 13.6, shown: '13.6'},
          {name: 'ปรับ รอบที่ 1 (ตัวที่เผยแพร่)', value: 13.4, shown: '13.4', best: true},
          {name: 'ปรับ รอบที่ 2', value: 14.1, shown: '14.1'},
          {name: 'ปรับ รอบที่ 3', value: 13.7, shown: '13.7'}
        ]},
        basis: 'รูปทดสอบ 559 รูปชุดเดิม เทรนรอบละ 300 steps'
      },
      {
        kind: 'measured', verdict: 'dropped', chip: 'ไม่ช่วย แค่เท่ากัน',
        title: 'เพิ่มลายมือจากชุดที่ใหญ่กว่า ช่วยไหม?',
        tried: 'เอารูปจากชุดสาธารณะที่ใหญ่กว่ามาผสม ลองสามปริมาณไม่เท่ากัน',
        result: 'ได้ตั้งแต่ 13.4 ถึง 14.5 แล้วแต่ปริมาณ ตัวที่ดีที่สุดผ่านทุกเกณฑ์เหมือนกัน เสมอกับตัวที่เผยแพร่',
        so: 'เก็บไว้เป็นตัวสำรองใน branch ของมันเอง เพราะแค่เท่ากัน ไม่ได้ดีกว่า',
        basis: 'รูปทดสอบ 559 รูปชุดเดิม เทรนรอบละ 300 steps'
      },
      {
        kind: 'measured', verdict: 'open',
        title: 'มันอ่านออกจริง หรือแค่จำได้?',
        tried: 'บางประโยคอยู่ทั้งในชุดฝึกและในข้อสอบ ผมเลยทำข้อสอบใหม่ที่ไม่มีประโยคซ้ำเลย แล้วเทรนใหม่ตั้งแต่ต้น 1,500 steps',
        result: 'ผิดลดจาก 9.1 เหลือ 8.1 ใน 100 แต่ข้อความยาวบางอันแย่ลงมาก ส่วนอีกชุดที่ยากกว่า ลดจาก 61.6 เหลือ 55.1 ซึ่งยังผิดเกินครึ่ง',
        so: 'ไม่ปล่อยทั้งคู่ ชุดที่ยากกว่าบอกขีดจำกัดของมันได้ชัดที่สุด',
        basis: 'รูป 916 รูป และชุดที่ยากกว่าอีก 902 รูป เทียบกับส่วนเสริมตัวก่อนหน้า เป็นข้อสอบคนละชุด ห้ามเอาไปเทียบกับ 13.4 ข้างบน'
      }
    ],
    takeaway: 'การสอนทำให้โมเดลผิดน้อยลงครึ่งหนึ่ง หลังจากนั้นปรับอะไรคะแนนก็ขยับแค่ราวหนึ่งแต้ม ซึ่งใกล้เคียงกับโชค จะดีขึ้นจริงอีกครั้งต้องแก้ที่ข้อความยาวและลายมือที่ไม่คุ้น',
    deeper: {
      lead: 'ครึ่งนี้เล่าว่ารูปกลายเป็นข้อความได้ยังไง เทรนตรงไหนบ้าง และแต่ละเวอร์ชันต้องผ่านด่านอะไร ไม่อ่านก็เข้าใจโปรเจกต์นี้ได้',
      builtWith: 'Qwen2.5-VL · Typhoon OCR 7B · PEFT / LoRA · Transformers',
      terms: [
        {term: 'OCR', plain: 'การแปลงรูปของตัวหนังสือให้เป็นข้อความที่คอมพิวเตอร์แก้ไขได้'},
        {term: 'LoRA หรือ adapter', plain: 'ส่วนเสริมเล็กๆ ที่เทรนไว้ข้างโมเดลใหญ่ โดยโมเดลใหญ่ไม่เปลี่ยนเลย'},
        {term: 'Base model', plain: 'โมเดลใหญ่ที่คนอื่นทำไว้แล้ว ในที่นี้คือ Typhoon OCR 7B'},
        {term: 'Character error rate (CER)', plain: 'สัดส่วนตัวอักษรที่อ่านผิด 0.13 คือผิดราว 13 ตัวใน 100'},
        {term: 'JSON', plain: 'รูปแบบข้อความที่เป็นระเบียบ โปรแกรมอื่นอ่านต่อได้โดยไม่ต้องเดา'},
        {term: 'Prompt', plain: 'คำสั่งที่ส่งให้โมเดลไปพร้อมกับรูป'}
      ]
    },
    nextLead: 'แต่ละข้อมาจากจุดอ่อนที่การทดลองข้างบนเผยให้เห็น',
    next: [
      {title: 'แก้เรื่องข้อความยาวก่อน', why: 'ข้อความสั้นผิดราว 3 ตัวใน 100 แต่ข้อความยาวผิดราว 22 ความผิดที่เหลือส่วนใหญ่อยู่ตรงนี้'},
      {title: 'สอนลายมือให้หลากหลายขึ้น', why: 'กับชุดที่ยากกว่า มันยังอ่านผิดเกินครึ่ง แปลว่ายังรับมือกับลายมือที่ไม่เหมือนชุดฝึกไม่ได้'},
      {title: 'ทำแต่ละสูตรซ้ำหลายรอบก่อนเลือก', why: 'สูตรเดียวกันให้ผลตั้งแต่ 13.4 ถึง 14.1 ผลดีรอบเดียวอาจเป็นแค่โชค'},
      {title: 'ลองกับแบบฟอร์มและเอกสารทั้งหน้า', why: 'ทุกการทดสอบที่ผ่านมาเป็นลายมือทีละชิ้น หน้าเต็มที่มีช่องและตารางยังไม่เคยลอง'}
    ]
  }
})

const screens = import.meta.glob<string>('~/assets/ui/thai-handwriting-ocr/*.{png,jpg,jpeg,webp}', {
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
        <OcrScene/>
        <SystemScreens :files="screens" slug="thai-handwriting-ocr"/>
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

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <p v-reveal="{ y: 20 }" class="text-sm text-ink-dim mt-8">
        {{ copy.publishedOn }}
        <a class="text-accent hover:underline"
           href="https://huggingface.co/sivakorn-su/typhoon-ocr-7b-thai-handwriting-lora-v1"
           rel="noopener noreferrer" target="_blank">sivakorn-su/typhoon-ocr-7b-thai-handwriting-lora-v1</a>.
        {{ copy.licence }}
      </p>

      <NextSteps :lead="story.nextLead" :steps="story.next"/>
    </div>
  </div>
</template>
