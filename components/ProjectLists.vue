<script lang="ts" setup>
// Brand names (THAI_KK, MYWAWA, WAWA-X, TCRSS) stay as-is; only the
// descriptive copy is translated.
const projectList = [
  {
    id: 1,
    labelKey: 'projectList.meetingTranscription.label',
    descriptionKey: 'projectList.meetingTranscription.description',
    image: '/icons/meeting-interview-svgrepo-com.svg',
    link: '/my-projects/meeting-transcription',
    internal: true,
  },
  {
    id: 2,
    labelKey: 'projectList.thaikk.label',
    descriptionKey: 'projectList.thaikk.description',
    image: '/project/THAI_KK.png',
    link: 'https://www.thaikk-shop.com/',
  },
  {
    id: 3,
    labelKey: 'projectList.mywawa.label',
    descriptionKey: 'projectList.mywawa.description',
    image: '/project/MYWAWA.png',
    link: 'https://www.mywawa.me/',
  },
  {
    id: 4,
    labelKey: 'projectList.wawax.label',
    descriptionKey: 'projectList.wawax.description',
    image: '/project/WAWA-X.png',
    link: 'https://www.wawa-x.com/',
  },
  {
    id: 5,
    labelKey: 'projectList.wawaProvince.label',
    descriptionKey: 'projectList.wawaProvince.description',
    image: '/project/Wawa Province.png',
    link: 'https://www.mywawa.me/wawaprovince',
  },
  {
    id: 6,
    labelKey: 'projectList.tcrss.label',
    descriptionKey: 'projectList.tcrss.description',
    image: '/project/TCRSS.png',
    link: 'https://staging.tcrss.com/',
  },
]
</script>

<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-6xl mx-auto py-12 lg:py-24 justify-center items-center ">
    <div class="grid grid-cols-1 gap-4 lg:gap-4 lg:grid-cols-3 ">
      <ProjectCard
          v-for="item in projectList"
          :key="item.id"
          :item="item"
      />
    </div>
  </div>
</template>
