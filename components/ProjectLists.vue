<script lang="ts" setup>
/** plain one-liners for the cards that open a project page, by project id */
const {tm} = useI18n()
const plain = tm<Record<number, string>>({
  en: {
    7: 'Ask in everyday language, and get answers from the company\'s own documents',
    8: 'Turns a photo of Thai handwriting into text you can edit',
    9: 'An AI research assistant that shows who said what, and when',
    10: 'Finds possible traffic violations in dashcam clips for a person to check',
    1: 'Turns a meeting recording into a record of who said what'
  },
  th: {
    7: 'ถามด้วยภาษาพูด แล้วได้คำตอบจากเอกสารของบริษัทเอง',
    8: 'เปลี่ยนรูปลายมือไทยเป็นข้อความที่แก้ไขต่อได้',
    9: 'ผู้ช่วยค้นคว้าการลงทุนที่บอกได้ว่าใครพูดอะไร เมื่อไร',
    10: 'หาจุดที่อาจทำผิดกฎจราจรจากกล้องหน้ารถ ให้คนตรวจ',
    1: 'เปลี่ยนไฟล์อัดประชุมเป็นบันทึกว่าใครพูดอะไร'
  }
})

const projectList = ref([
  {
    'id': 7,
    'label': 'AI Chatbot Platform',
    // no screenshot yet — the card falls back to a placeholder panel until one
    // is dropped in at this path
    'image': '/project/ai-chatbot-platform.png',
    'link': '/my-projects/ai-chatbot-platform',
  },
  {
    'id': 8,
    'label': 'Thai Handwriting OCR',
    'image': '/project/thai-handwriting-ocr.png',
    'link': '/my-projects/thai-handwriting-ocr',
  },
  {
    'id': 9,
    'label': 'Research Knowledge Graph + MCP',
    'image': '/project/research-knowledge-graph.png',
    'link': '/my-projects/research-knowledge-graph',
  },
  {
    'id': 10,
    'label': 'RoadWatch',
    'image': '/project/roadwatch.png',
    'link': '/my-projects/roadwatch',
  },
  {
    'id': 1,
    'label': 'Meeting Transcription',
    'image': '/icons/meeting-interview-svgrepo-com.svg',
    'link': '/my-projects/meeting-transcription',
  },
  {
    'id': 2,
    'label': 'THAI_KK',
    'description': 'Laravel and Vue.js e-commerce platform',
    'image': '/project/THAI_KK.png',
    'link': 'https://www.thaikk-shop.com/',
  },
  {
    'id': 3,
    'label': 'MYWAWA',
    'description': 'Website E-Commerce',
    'image': '/project/MYWAWA.png',
    'link': 'https://www.mywawa.me/',
  },
  {
    'id': 4,
    'label': 'WAWA-X',
    'description': 'SOFTWARE HOUSE',
    'image': '/project/WAWA-X.png',
    'link': 'https://www.wawa-x.com/',
  },
  {
    'id': 5,
    'label': 'Wawa Province',
    'description': 'Website E-Commerce For FTI',
    'image': '/project/Wawa Province.png',
    'link': 'https://www.mywawa.me/wawaprovince',
  },
  {
    'id': 6,
    'label': 'TCRSS',
    'description': 'INFORMATIVE Website',
    'image': '/project/TCRSS.png',
    'link': 'https://staging.tcrss.com/',
  },
]);
</script>

<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-6xl mx-auto py-12 lg:py-24 justify-center items-center ">
    <div v-reveal:stagger="{ each: 0.1, y: 38 }" class="grid grid-cols-1 lg:gap-4 lg:grid-cols-3 ">
      <ProjectCard
          v-for="(item, index) in projectList"
          :key="item.id"
          :item="{ ...item, description: plain[item.id] ?? item.description }"
      />
    </div>
  </div>
</template>

<style scoped>

</style>
