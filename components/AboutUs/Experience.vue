<script lang="ts" setup>
import {computed} from 'vue'
import JourneyPath from '~/components/JourneyPath.vue'

/**
 * The four jobs, walked rather than listed. A career is a route with distance
 * between its stops, and the journey component says so; a bulleted list does
 * not. Same machinery as the question's route on the chatbot project page.
 */

const {tm} = useI18n()

/** employer names, places and technologies are proper names and stay as they are */
const copy = tm({
  en: {
    heading: '💼\u00a0 Experience',
    lead: 'Four stops, in the order they happened. An internship that shipped to production, a research term abroad, two years of backend work, and the AI platform I build now.',
    hint: 'Scroll, and follow the route',
    stops: [
      {title: 'Full Stack Developer Intern', meta: 'May – September 2022 · .NET', points: [
        'Built an internal ASP.NET MVC and MSSQL application and saw it through to the production server.',
        'Fixed bugs against real user feedback, and wrote test cases for work built in-house and by contractors.']},
      {title: 'Cooperative Education Student', meta: 'October – December 2022 · Research', points: [
        'Researched speech recognition and Dynamic Time Warping for detecting dynamic sounds, in Python.',
        'Applied machine learning to how Taiwanese speakers pronounce Japanese.']},
      {title: 'Backend Software Engineer', meta: 'May 2023 – February 2025 · PHP Laravel', points: [
        'Built and maintained Laravel applications on MySQL and PostgreSQL.',
        'Designed RESTful APIs, and supported delivery on the front end with Vue.js and Nuxt.js.',
        'Worked directly with clients, turning what they asked for into software that shipped.']},
      {title: 'Software Developer', meta: 'April 2025 – present · .NET, FastAPI, Next.js', points: [
        'Designed an AI chatbot platform for concurrent business use: retrieval, image generation, credit-based usage and agentic function calling.',
        'Built the retrieval layer on LightRAG, and put a LiteLLM gateway in front of a pool of hosted and self-hosted models.',
        'Built an API gateway, HR and researcher management systems, and a meeting transcription service.']}
    ]
  },
  th: {
    heading: '💼\u00a0 ประสบการณ์ทำงาน',
    lead: 'สี่จุด เรียงตามลำดับที่เกิดขึ้นจริง ฝึกงานที่ได้ส่งขึ้น production หนึ่งเทอมวิจัยที่ต่างประเทศ สองปีกับงานหลังบ้าน และแพลตฟอร์ม AI ที่ทำอยู่ตอนนี้',
    hint: 'เลื่อนลง แล้วเดินตามเส้นทางไป',
    stops: [
      {title: 'นักศึกษาฝึกงาน Full Stack Developer', meta: 'พฤษภาคม – กันยายน 2565 · .NET', points: [
        'สร้างแอปพลิเคชันภายในด้วย ASP.NET MVC และ MSSQL แล้วดูแลจนขึ้น production server',
        'แก้บั๊กจาก feedback ของผู้ใช้จริง และเขียน test case ให้ทั้งงานที่ทำเองและงานที่จ้างข้างนอก']},
      {title: 'นักศึกษาสหกิจศึกษา', meta: 'ตุลาคม – ธันวาคม 2565 · งานวิจัย', points: [
        'วิจัยเรื่อง speech recognition และ Dynamic Time Warping สำหรับตรวจจับเสียงที่เปลี่ยนแปลง ด้วย Python',
        'ใช้ machine learning กับการออกเสียงภาษาญี่ปุ่นของคนไต้หวัน']},
      {title: 'วิศวกรซอฟต์แวร์ฝั่งหลังบ้าน', meta: 'พฤษภาคม 2566 – กุมภาพันธ์ 2568 · PHP Laravel', points: [
        'สร้างและดูแลแอปพลิเคชัน Laravel บน MySQL และ PostgreSQL',
        'ออกแบบ RESTful API และช่วยงานฝั่งหน้าบ้านด้วย Vue.js และ Nuxt.js',
        'ทำงานกับลูกค้าโดยตรง แปลงสิ่งที่เขาขอให้กลายเป็นซอฟต์แวร์ที่ส่งมอบได้จริง']},
      {title: 'นักพัฒนาซอฟต์แวร์', meta: 'เมษายน 2568 – ปัจจุบัน · .NET, FastAPI, Next.js', points: [
        'ออกแบบแพลตฟอร์มแชทบอท AI สำหรับการใช้งานพร้อมกันในองค์กร: retrieval, การสร้างภาพ, ระบบเครดิต และ agentic function calling',
        'สร้างชั้น retrieval บน LightRAG และวาง LiteLLM gateway ไว้หน้ากองโมเดลทั้งที่ hosted และรันเอง',
        'สร้าง API gateway, ระบบจัดการบุคลากรและนักวิจัย และระบบถอดเสียงประชุม']}
    ]
  }
})

/** icons and the employer each stop belongs to, shared by both languages */
const STOP_SHAPE = [
  {icon: 'building', tag: 'BLCP Power · Rayong'},
  {icon: 'flask', tag: 'Tamkang University · Taiwan'},
  {icon: 'braces', tag: 'Wawa Service and Marketing'},
  {icon: 'rocket', tag: 'Zenith Comp'}
]

const stops = computed(() => STOP_SHAPE.map((x, i) => ({...x, ...copy.value.stops[i]})))
</script>

<template>
  <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto py-10 text-ink">
    <h2 v-reveal:words="{ each: 0.07 }" class="text-4xl font-medium leading-tight mb-4 text-center">
      {{ copy.heading }}
    </h2>
    <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed text-center max-w-2xl mx-auto mb-10">
      {{ copy.lead }}
    </p>

    <JourneyPath :hint="copy.hint" :pace="58" :stops="stops"/>
  </section>
</template>
