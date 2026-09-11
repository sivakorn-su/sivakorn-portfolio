<template>
  <MeetingRoom></MeetingRoom>
</template>
<script lang="ts" setup>
import MeetingRoom from "~/components/ProjectDetail/MeetingRoom.vue";

const {t} = useI18n()

useSeoMeta({
  title: () => t('seo.meetingRoom.title'),
  description: () => t('seo.meetingRoom.description'),
  ogTitle: () => t('seo.meetingRoom.title'),
  ogDescription: () => t('seo.meetingRoom.description')
})
</script>
