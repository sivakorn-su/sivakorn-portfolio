<script lang="ts" setup>
import {computed} from 'vue'
import JourneyPath from '~/components/JourneyPath.vue'

/**
 * One question's route through the platform. The journey itself lives in
 * JourneyPath, which the career path on /about-my-self uses too; this file is
 * only the six stops and what happens at each one.
 */

const {tm} = useI18n()

/** service and model names are the tags, and stay verbatim in both languages */
const copy = tm({
  en: {
    hint: 'Scroll, and follow the question',
    stops: [
      {icon: 'chat', tag: 'OpenWebUI', title: 'It gets typed', body: 'Someone asks something in the chat window. Nothing below this point happens until they do.'},
      {icon: 'credit', tag: 'FastAPI', title: 'It gets paid for', body: 'Credits are checked and deducted before any work starts, so a request that cannot be paid for costs nothing to refuse.'},
      {icon: 'vector', tag: 'bge-m3', title: 'It gets placed', body: 'The same model that read the documents turns the question into a point, in the same space, so that the two can be compared at all.'},
      {icon: 'search', tag: 'LightRAG · Qdrant', title: 'It finds its neighbours', body: 'The closest passages come back, along with whatever the extracted connections say belongs beside them.'},
      {icon: 'prompt', tag: 'Prompt', title: 'It gets company', body: 'Instructions, those passages and the question are folded into a single request. Only now is a model involved at all.'},
      {icon: 'chip', tag: 'LiteLLM · vLLM', title: 'It comes back answered', body: 'LiteLLM decides which model serves it, vLLM runs the ones kept in-house, and the answer arrives in the window it was typed into.'}
    ]
  },
  th: {
    hint: 'เลื่อนลง แล้วตามคำถามไป',
    stops: [
      {icon: 'chat', tag: 'OpenWebUI', title: 'มันถูกพิมพ์ขึ้นมา', body: 'มีคนถามอะไรสักอย่างในหน้าแชท ทุกอย่างใต้จุดนี้ไม่เกิดขึ้นเลยจนกว่าเขาจะถาม'},
      {icon: 'credit', tag: 'FastAPI', title: 'มันถูกจ่ายเงิน', body: 'เครดิตถูกตรวจและหักก่อนงานใดๆ จะเริ่ม คำขอที่จ่ายไม่ไหวจึงไม่มีต้นทุนที่จะปฏิเสธ'},
      {icon: 'vector', tag: 'bge-m3', title: 'มันถูกวางลงในปริภูมิ', body: 'โมเดลตัวเดียวกับที่อ่านเอกสารแปลงคำถามเป็นจุดหนึ่ง ในปริภูมิเดียวกัน ทั้งสองอย่างถึงจะเทียบกันได้'},
      {icon: 'search', tag: 'LightRAG · Qdrant', title: 'มันหาเพื่อนบ้านเจอ', body: 'ย่อหน้าที่ใกล้ที่สุดกลับมา พร้อมกับสิ่งที่ความเชื่อมโยงที่สกัดไว้บอกว่าควรอยู่ข้างๆ กัน'},
      {icon: 'prompt', tag: 'Prompt', title: 'มันได้เพื่อนร่วมทาง', body: 'คำสั่ง ย่อหน้าเหล่านั้น และคำถาม ถูกพับรวมเป็นคำขอเดียว ถึงตรงนี้เท่านั้นที่โมเดลเข้ามาเกี่ยว'},
      {icon: 'chip', tag: 'LiteLLM · vLLM', title: 'มันกลับมาพร้อมคำตอบ', body: 'LiteLLM ตัดสินว่าโมเดลไหนจะรับงาน vLLM รันตัวที่เก็บไว้ในบ้าน แล้วคำตอบก็มาโผล่ในหน้าต่างที่พิมพ์คำถามลงไป'}
    ]
  }
})

const stops = computed(() => copy.value.stops)
</script>

<template>
  <JourneyPath :hint="copy.hint" :stops="stops"/>
</template>
