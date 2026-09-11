<script lang="ts" setup>
interface ProjectItem {
  labelKey: string
  descriptionKey: string
  image: string
  link: string
  internal?: boolean
}

defineProps<{ item: ProjectItem }>()

const localePath = useLocalePath()
const {t} = useI18n()
</script>

<template>
  <UCard
      class="group transition-all duration-300 hover:shadow-lg active:scale-95 sm:hover:scale-105
           hover:shadow-accent/50 touch-manipulation backdrop-blur-sm"
  >
    <img
        :alt="t(item.labelKey)"
        :src="item.image"
        class="w-full h-48 object-cover rounded-t-lg transition-transform group-hover:opacity-90"
    />
    <div class="space-y-2 mt-4">
      <h4 class="font-medium text-content group-hover:text-accent transition-colors">
        {{ t(item.labelKey) }}
      </h4>
      <p class="text-content-muted text-sm">
        {{ t(item.descriptionKey) }}
      </p>
    </div>
    <div class="mt-4 text-right">
      <NuxtLink
          v-if="item.internal"
          :to="localePath(item.link)"
          class="group-hover:bg-accent-soft text-accent rounded-lg py-2 px-4 inline-block transition-colors"
      >
        {{ t('projectList.view') }}
      </NuxtLink>
      <a
          v-else
          :href="item.link"
          class="group-hover:bg-accent-soft text-accent rounded-lg py-2 px-4 inline-block transition-colors"
          rel="noopener noreferrer"
          target="_blank"
      >
        {{ t('projectList.view') }}
      </a>
    </div>
  </UCard>
</template>
