<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto py-6 text-content">
    <!-- Main Content -->
    <div class="py-12">
      <h1 class="text-4xl md:text-5xl font-medium leading-tight mb-16 text-center">
        <span aria-hidden="true">📜</span> &nbsp; {{ $t('certificate.heading') }} &nbsp; <span aria-hidden="true">🏆</span>
      </h1>

      <div class="space-y-6 text-xl justify-center items-center px-5">
        <div
            v-for="item in certificates"
            :key="item.issuer"
            class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-edge pb-4"
        >
          <div class="flex items-center space-x-6">
            <img :alt="`${item.issuer} logo`" :src="item.logo" class="w-16 h-16 object-contain">
            <div class="px-4">
              <div class="font-semibold">
                <span aria-hidden="true">{{ item.emoji }}</span> &nbsp; {{ $t(item.titleKey) }}
              </div>
              <div class="text-content-muted text-base">{{ item.issuer }}</div>
            </div>
          </div>
          <NuxtLink
              :to="item.link"
              class="text-accent hover:underline whitespace-nowrap text-base"
              target="_blank"
          >
            <span aria-hidden="true">🔗</span> &nbsp; {{ $t('certificate.view') }}
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
// Issuer names are proper nouns and stay as-is in both locales.
const certificates = [
  {
    titleKey: 'certificate.systemDesign',
    issuer: 'ARIT Company Limited',
    logo: '/icons/arit.png',
    emoji: '💻',
    link: 'https://tpqi-net.tpqi.go.th/cer/print/MTMwODU2'
  },
  {
    titleKey: 'certificate.applicationEssentials',
    issuer: 'ICDL',
    logo: '/icons/ICDL.svg.png',
    emoji: '📱',
    link: 'https://profile.icdlasia.org/fa3cc120-7a61-4b21-817c-af74b2f4a850'
  }
]
</script>
