<script lang="ts" setup>
import {computed, onMounted, ref} from 'vue'

const {t} = useI18n()

interface Prop {
  item: any
}

const props = defineProps<Prop>()

/**
 * Same test as navigateToProject in ProjectSection.vue: anything absolute goes
 * out to a new tab, anything else is a route on this site. The card used to send
 * every link through target="_blank", which turned an internal link into a full
 * document load — and a full reload means ScrollSmoother and every reveal on the
 * destination page start over.
 */
const isExternal = computed(() => String(props.item.link ?? '').startsWith('http'))

/** projects that can only be shown as diagrams have no screenshot to show yet */
const imageBroken = ref(false)
const imgEl = ref<HTMLImageElement | null>(null)

// the server-rendered <img> starts loading before Vue hydrates, so a 404 fires
// its error event with no listener attached yet. Re-check the element once on
// mount; a finished load with no intrinsic width is a load that failed.
onMounted(() => {
  const el = imgEl.value
  if (el?.complete && el.naturalWidth === 0) imageBroken.value = true
})
</script>

<template>
  <UCard
      class="group transition-all duration-300 hover:shadow-lg active:scale-95 sm:hover:scale-105
           hover:shadow-purple-500/50 touch-manipulation backdrop-blur-sm"
  >
    <img
        v-if="item.image && !imageBroken"
        ref="imgEl"
        :alt="item.label"
        :src="item.image"
        class="w-full h-48 object-cover rounded-t-lg transition-transform group-hover:opacity-90"
        @error="imageBroken = true"
    />
    <div
        v-else
        aria-hidden="true"
        class="w-full h-48 rounded-t-lg flex items-center justify-center
               bg-gradient-to-br from-accent-fill via-surface to-warn-fill"
    >
      <span class="text-4xl">🧩</span>
    </div>

    <div class="space-y-2 mt-4">
      <h4 class="font-medium group-hover:text-accent-link transition-colors">
        {{ item.label }}
      </h4>
      <p class="text-ink-muted  text-sm">
        {{ item.description }}
      </p>
    </div>
    <div class="mt-4 text-right">
      <NuxtLink
          v-if="!isExternal"
          :to="item.link"
          class="group-hover:bg-accent-fill-soft text-accent-link  rounded-lg py-2 px-4 inline-block transition-colors"
      >
        View Project
      </NuxtLink>
      <a
          v-else
          :href="item.link"
          class="group-hover:bg-accent-fill-soft text-accent-link  rounded-lg py-2 px-4 inline-block transition-colors"
          rel="noopener noreferrer"
          target="_blank"
      >
        View Project
      </a>
    </div>
  </UCard>
</template>

<style scoped>
</style>
