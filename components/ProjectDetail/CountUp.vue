<script lang="ts" setup>
import {onBeforeUnmount, ref} from 'vue'
import {animate} from 'animejs'
import {usePlayInView} from '~/composables/usePlayInView'

/** A figure that counts up from zero the first time it scrolls into view. */

const props = withDefaults(defineProps<{ value: number; suffix?: string; decimals?: number; duration?: number }>(), {
  suffix: '',
  decimals: 0,
  duration: 1400
})

const root = ref<HTMLElement | null>(null)
const shown = ref(props.value.toFixed(props.decimals))
let anim: ReturnType<typeof animate> | null = null

const prime = () => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  shown.value = (0).toFixed(props.decimals)
}

const play = () => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const state = {n: 0}
  anim = animate(state, {
    n: props.value,
    duration: props.duration,
    ease: 'out(3)',
    onUpdate: () => { shown.value = state.n.toFixed(props.decimals) }
  })
}

usePlayInView(root, play, prime, 0.6)
onBeforeUnmount(() => anim?.pause())
</script>

<template>
  <span ref="root">{{ shown }}{{ suffix }}</span>
</template>
