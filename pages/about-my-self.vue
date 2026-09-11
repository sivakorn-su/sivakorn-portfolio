<template>
  <AboutUs></AboutUs>
</template>
<script lang="ts" setup>
const {t} = useI18n()

useSeoMeta({
  title: () => t('seo.about.title'),
  description: () => t('seo.about.description'),
  ogTitle: () => t('seo.about.title'),
  ogDescription: () => t('seo.about.description')
})
</script>
