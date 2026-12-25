<template>
  <section class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto py-6 lg:py-24">
    <h2 v-reveal:words="{ each: 0.07 }" class="text-4xl font-bold text-center mb-12">{{ copy.heading }}</h2>

    <div v-reveal:stagger="{ each: 0.11, y: 38 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <article
          v-for="group in skillGroups"
          :key="group.title"
          class="bg-surface rounded-lg border border-line-soft p-6 shadow-sm"
      >
        <h3 class="text-xl font-semibold text-ink mb-4">{{ group.title }}</h3>
        <div class="flex flex-wrap gap-2">
          <span
              v-for="skill in group.skills"
              :key="skill"
              class="px-3 py-2 rounded-full bg-warn-fill text-ink text-sm font-medium"
          >
            {{ skill }}
          </span>
        </div>
      </article>
    </div>
  </section>
</template>

<script lang="ts" setup>
import {computed} from 'vue'

const {tm} = useI18n()

/** the technologies are proper names and never translate; only the groups do */
const SKILLS = [
  ['HTML', 'CSS', 'JavaScript', 'PHP', 'Python', 'SQL'],
  ['Vue.js', 'Nuxt.js', 'Next.js', 'React.js', 'Svelte', 'Laravel', 'FastAPI', 'ASP.NET MVC', 'Tailwind CSS'],
  ['MSSQL', 'MySQL', 'PostgreSQL'],
  ['Git', 'CI/CD', 'Docker', 'Cloudflare', 'AWS S3']
]

const copy = tm({
  en: {
    heading: '🛠️ Main Stacks',
    groups: ['Languages', 'Frameworks & Libraries', 'Databases', 'Tools & Platforms']
  },
  th: {
    heading: '🛠️ เครื่องมือหลักที่ใช้',
    groups: ['ภาษาโปรแกรม', 'เฟรมเวิร์กและไลบรารี', 'ฐานข้อมูล', 'เครื่องมือและแพลตฟอร์ม']
  }
})

const skillGroups = computed(() => copy.value.groups.map((title, i) => ({title, skills: SKILLS[i]})))
</script>
