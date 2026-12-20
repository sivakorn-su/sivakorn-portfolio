<script lang="ts" setup>
const projectList = ref([
  {
    'id': 7,
    'label': 'AI Chatbot Platform',
    'description': 'RAG chatbot on Qdrant and vLLM, behind a LiteLLM gateway',
    // no screenshot yet — the card falls back to a placeholder panel until one
    // is dropped in at this path
    'image': '/project/ai-chatbot-platform.png',
    'link': '/my-projects/ai-chatbot-platform',
  },
  {
    'id': 8,
    'label': 'Thai Handwriting OCR',
    'description': 'A LoRA on Typhoon OCR 7B that reads handwritten Thai',
    'image': '/project/thai-handwriting-ocr.png',
    'link': '/my-projects/thai-handwriting-ocr',
  },
  {
    'id': 9,
    'label': 'Research Knowledge Graph + MCP',
    'description': 'Neo4j graph of LLM-extracted claims, served to assistants over a read-only MCP server',
    'image': '/project/research-knowledge-graph.png',
    'link': '/my-projects/research-knowledge-graph',
  },
  {
    'id': 10,
    'label': 'RoadWatch',
    'description': 'YOLO11 and ByteTrack find traffic violations in dashcam clips for human review',
    'image': '/project/roadwatch.png',
    'link': '/my-projects/roadwatch',
  },
  {
    'id': 1,
    'label': 'Meeting Transcription',
    'description': 'Diarization that survives people talking over each other',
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
          :item="item"
      />
    </div>
  </div>
</template>

<style scoped>

</style>
