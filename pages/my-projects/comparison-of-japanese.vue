<template>
  <ComparisonOfJapanese></ComparisonOfJapanese>
</template>
<script lang="ts" setup>
import ComparisonOfJapanese from "~/components/ProjectDetail/ComparisonOfJapanese.vue";

const {t} = useI18n()

useSeoMeta({
  title: () => t('seo.japanese.title'),
  description: () => t('seo.japanese.description'),
  ogTitle: () => t('seo.japanese.title'),
  ogDescription: () => t('seo.japanese.description')
})
</script>
