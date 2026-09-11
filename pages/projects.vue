<template>
  <ProjectLists></ProjectLists>
</template>
<script lang="ts" setup>
const {t} = useI18n()

useSeoMeta({
  title: () => t('seo.projects.title'),
  description: () => t('seo.projects.description'),
  ogTitle: () => t('seo.projects.title'),
  ogDescription: () => t('seo.projects.description')
})
</script>
