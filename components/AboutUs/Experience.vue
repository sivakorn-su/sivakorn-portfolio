<script lang="ts" setup>
import JourneyPath from '~/components/JourneyPath.vue'

/**
 * The four jobs, walked rather than listed. A career is a route with distance
 * between its stops, and the journey component says so; a bulleted list does
 * not. Same machinery as the question's route on the chatbot project page.
 */

const stops = [
  {
    icon: 'building', tag: 'BLCP Power · Rayong',
    title: 'Full Stack Developer Intern',
    meta: 'May – September 2022 · .NET',
    points: [
      'Built an internal ASP.NET MVC and MSSQL application and saw it through to the production server.',
      'Fixed bugs against real user feedback, and wrote test cases for work built in-house and by contractors.'
    ]
  },
  {
    icon: 'flask', tag: 'Tamkang University · Taiwan',
    title: 'Cooperative Education Student',
    meta: 'October – December 2022 · Research',
    points: [
      'Researched speech recognition and Dynamic Time Warping for detecting dynamic sounds, in Python.',
      'Applied machine learning to how Taiwanese speakers pronounce Japanese.'
    ]
  },
  {
    icon: 'braces', tag: 'Wawa Service and Marketing',
    title: 'Backend Software Engineer',
    meta: 'May 2023 – February 2025 · PHP Laravel',
    points: [
      'Built and maintained Laravel applications on MySQL and PostgreSQL.',
      'Designed RESTful APIs, and supported delivery on the front end with Vue.js and Nuxt.js.',
      'Worked directly with clients, turning what they asked for into software that shipped.'
    ]
  },
  {
    icon: 'rocket', tag: 'Zenith Comp',
    title: 'Software Developer',
    meta: 'April 2025 – present · .NET, FastAPI, Next.js',
    points: [
      'Designed an AI chatbot platform for concurrent business use: retrieval, image generation, credit-based usage and agentic function calling.',
      'Built the retrieval layer on LightRAG, and put a LiteLLM gateway in front of a pool of hosted and self-hosted models.',
      'Built an API gateway, HR and researcher management systems, and a meeting transcription service.'
    ]
  }
]
</script>

<template>
  <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto py-10 text-black">
    <h2 v-reveal:words="{ each: 0.07 }" class="text-4xl font-medium leading-tight mb-4 text-center">
      💼 &nbsp; Experience
    </h2>
    <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed text-center max-w-2xl mx-auto mb-10">
      Four stops, in the order they happened. An internship that shipped to production, a research term abroad,
      two years of backend work, and the AI platform I build now.
    </p>

    <JourneyPath :stops="stops" hint="Scroll, and follow the route" :pace="58"/>
  </section>
</template>
