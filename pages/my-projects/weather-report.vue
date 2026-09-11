<template>
  <weather-report-blcp></weather-report-blcp>
</template>
<script lang="ts" setup>
import WeatherReportBlcp from "~/components/ProjectDetail/WeatherReportBlcp.vue";

const {t} = useI18n()

useSeoMeta({
  title: () => t('seo.weather.title'),
  description: () => t('seo.weather.description'),
  ogTitle: () => t('seo.weather.title'),
  ogDescription: () => t('seo.weather.description')
})
</script>
