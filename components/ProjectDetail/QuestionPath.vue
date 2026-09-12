<script lang="ts" setup>
import JourneyPath from '~/components/JourneyPath.vue'

/**
 * One question's route through the platform. The journey itself lives in
 * JourneyPath, which the career path on /about-my-self uses too; this file is
 * only the six stops and what happens at each one.
 */

const stops = [
  {
    icon: 'chat', tag: 'OpenWebUI',
    title: 'It gets typed',
    body: 'Someone asks something in the chat window. Nothing below this point happens until they do.'
  },
  {
    icon: 'credit', tag: 'FastAPI',
    title: 'It gets paid for',
    body: 'Credits are checked and deducted before any work starts, so a request that cannot be paid for costs nothing to refuse.'
  },
  {
    icon: 'vector', tag: 'bge-m3',
    title: 'It gets placed',
    body: 'The same model that read the documents turns the question into a point, in the same space, so that the two can be compared at all.'
  },
  {
    icon: 'search', tag: 'LightRAG · Qdrant',
    title: 'It finds its neighbours',
    body: 'The closest passages come back, along with whatever the extracted connections say belongs beside them.'
  },
  {
    icon: 'prompt', tag: 'Prompt',
    title: 'It gets company',
    body: 'Instructions, those passages and the question are folded into a single request. Only now is a model involved at all.'
  },
  {
    icon: 'chip', tag: 'LiteLLM · vLLM',
    title: 'It comes back answered',
    body: 'LiteLLM decides which model serves it, vLLM runs the ones kept in-house, and the answer arrives in the window it was typed into.'
  }
]
</script>

<template>
  <JourneyPath :stops="stops" hint="Scroll, and follow it down"/>
</template>
